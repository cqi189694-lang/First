-- ============================================
-- 数据库迁移：分离 users 和 students 表
-- 建立一对多关系
-- ============================================

-- 开始事务
START TRANSACTION;

-- ============================================
-- 步骤1: 备份现有数据
-- ============================================

-- 备份 users 表
CREATE TABLE IF NOT EXISTS users_backup_20250314 AS SELECT * FROM users;

-- 备份 students 表（如果存在）
DROP TABLE IF EXISTS students_backup_20250314;
CREATE TABLE students_backup_20250314 AS SELECT * FROM students;

-- ============================================
-- 步骤2: 重建 students 表（新的结构）
-- ============================================

-- 删除旧的 students 表
DROP TABLE IF EXISTS students;

-- 创建新的 students 表
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '关联的登录账号',
    name VARCHAR(100) NOT NULL COMMENT '学生姓名',
    student_no VARCHAR(50) COMMENT '学号',
    grade VARCHAR(20) COMMENT '年级',
    class_name VARCHAR(50) COMMENT '班级',
    is_active INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_student_user (user_id),
    UNIQUE KEY idx_student_user_name (user_id, name),
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- ============================================
-- 步骤3: 从 users 表迁移学生数据到 students 表
-- ============================================

-- 插入数据：为每个有 name 的 user 创建一条 student 记录
INSERT INTO students (user_id, name, grade, class_name, is_active)
SELECT 
    id as user_id,
    COALESCE(name, username) as name,
    grade,
    class_name,
    COALESCE(is_active, 1)
FROM users
WHERE name IS NOT NULL OR role = 'student';

-- ============================================
-- 步骤4: 清理 users 表（移除学生相关字段）
-- ============================================

-- 先删除可能存在的索引
DROP INDEX IF EXISTS idx_user_role ON users;

-- 删除学生相关字段
ALTER TABLE users 
    DROP COLUMN IF EXISTS role,
    DROP COLUMN IF EXISTS name,
    DROP COLUMN IF EXISTS grade,
    DROP COLUMN IF EXISTS class_name;

-- 添加 user_type 字段
ALTER TABLE users 
    ADD COLUMN user_type VARCHAR(20) DEFAULT 'parent' COMMENT '用户类型: parent家长/teacher教师/admin管理员';

-- 创建新索引
CREATE INDEX idx_user_type ON users(user_type);

-- ============================================
-- 步骤5: 更新 mistakes 表
-- ============================================

-- 如果存在 user_id 列，需要迁移数据
SET @has_user_id = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_NAME = 'mistakes' AND COLUMN_NAME = 'user_id' AND TABLE_SCHEMA = DATABASE());

SET @has_student_id = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
                       WHERE TABLE_NAME = 'mistakes' AND COLUMN_NAME = 'student_id' AND TABLE_SCHEMA = DATABASE());

-- 如果只有 user_id 没有 student_id，需要转换
-- 注意：这里假设 user_id 和 student_id 是一一对应的（简化处理）
-- 实际情况可能需要根据业务逻辑调整

-- 添加 student_id 列（如果不存在）
SET @sql = IF(@has_student_id = 0, 
    'ALTER TABLE mistakes ADD COLUMN student_id INT NULL',
    'SELECT 1');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 如果有 user_id 数据，需要映射到 student_id
-- 这里简化处理：假设 user_id = student_id（一对一情况）
-- 实际情况应该查询 students 表获取正确的映射
UPDATE mistakes m
SET m.student_id = (
    SELECT s.id FROM students s 
    WHERE s.user_id = m.user_id 
    LIMIT 1
)
WHERE m.user_id IS NOT NULL AND m.student_id IS NULL;

-- 删除 user_id 列
ALTER TABLE mistakes DROP COLUMN IF EXISTS user_id;

-- 确保 student_id 不为空
ALTER TABLE mistakes MODIFY student_id INT NOT NULL;

-- 添加外键
ALTER TABLE mistakes 
    ADD CONSTRAINT fk_mistakes_student FOREIGN KEY (student_id) REFERENCES students(id);

-- ============================================
-- 步骤6: 更新 practice_records 表
-- ============================================

-- 添加 student_id 列（如果不存在）
SET @has_student_id_pr = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
                          WHERE TABLE_NAME = 'practice_records' AND COLUMN_NAME = 'student_id' AND TABLE_SCHEMA = DATABASE());

SET @sql = IF(@has_student_id_pr = 0, 
    'ALTER TABLE practice_records ADD COLUMN student_id INT NULL',
    'SELECT 1');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 迁移数据
UPDATE practice_records pr
SET pr.student_id = (
    SELECT s.id FROM students s 
    WHERE s.user_id = pr.user_id 
    LIMIT 1
)
WHERE pr.user_id IS NOT NULL AND pr.student_id IS NULL;

-- 删除 user_id 列
ALTER TABLE practice_records DROP COLUMN IF EXISTS user_id;

-- 确保 student_id 不为空
ALTER TABLE practice_records MODIFY student_id INT NOT NULL;

-- 添加外键
ALTER TABLE practice_records 
    ADD CONSTRAINT fk_practice_student FOREIGN KEY (student_id) REFERENCES students(id);

-- ============================================
-- 步骤7: 更新 mistake_tags 表
-- ============================================

-- 添加 student_id 列（如果不存在）
SET @has_student_id_mt = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
                          WHERE TABLE_NAME = 'mistake_tags' AND COLUMN_NAME = 'student_id' AND TABLE_SCHEMA = DATABASE());

SET @sql = IF(@has_student_id_mt = 0, 
    'ALTER TABLE mistake_tags ADD COLUMN student_id INT NULL',
    'SELECT 1');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 迁移数据
UPDATE mistake_tags mt
SET mt.student_id = (
    SELECT s.id FROM students s 
    WHERE s.user_id = mt.user_id 
    LIMIT 1
)
WHERE mt.user_id IS NOT NULL AND mt.student_id IS NULL;

-- 删除 user_id 列
ALTER TABLE mistake_tags DROP COLUMN IF EXISTS user_id;

-- 确保 student_id 不为空
ALTER TABLE mistake_tags MODIFY student_id INT NOT NULL;

-- 添加外键
ALTER TABLE mistake_tags 
    ADD CONSTRAINT fk_tags_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 重新创建唯一索引
DROP INDEX IF EXISTS idx_tag_user_name ON mistake_tags;
CREATE UNIQUE INDEX idx_tag_student_name ON mistake_tags(student_id, name);

-- ============================================
-- 步骤8: 更新 student_profiles 表
-- ============================================

-- 添加 student_id 列（如果不存在）
SET @has_student_id_sp = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
                          WHERE TABLE_NAME = 'student_profiles' AND COLUMN_NAME = 'student_id' AND TABLE_SCHEMA = DATABASE());

SET @sql = IF(@has_student_id_sp = 0, 
    'ALTER TABLE student_profiles ADD COLUMN student_id INT NULL',
    'SELECT 1');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 迁移数据
UPDATE student_profiles sp
SET sp.student_id = (
    SELECT s.id FROM students s 
    WHERE s.user_id = sp.user_id 
    LIMIT 1
)
WHERE sp.user_id IS NOT NULL AND sp.student_id IS NULL;

-- 删除 user_id 列
ALTER TABLE student_profiles DROP COLUMN IF EXISTS user_id;

-- 确保 student_id 不为空
ALTER TABLE student_profiles MODIFY student_id INT NOT NULL;

-- 添加外键
ALTER TABLE student_profiles 
    ADD CONSTRAINT fk_profile_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 重新创建唯一索引
DROP INDEX IF EXISTS idx_user_knowledge ON student_profiles;
DROP INDEX IF EXISTS idx_profile_user_knowledge ON student_profiles;
CREATE UNIQUE INDEX idx_profile_student_knowledge ON student_profiles(student_id, knowledge_point);

-- ============================================
-- 步骤9: 清理备份表（可选，确认无误后执行）
-- ============================================
-- DROP TABLE IF EXISTS users_backup_20250314;
-- DROP TABLE IF EXISTS students_backup_20250314;

-- ============================================
-- 完成
-- ============================================
COMMIT;

-- 验证结果
SELECT 'users' as table_name, COUNT(*) as record_count FROM users
UNION ALL
SELECT 'students', COUNT(*) FROM students
UNION ALL
SELECT 'mistakes', COUNT(*) FROM mistakes
UNION ALL
SELECT 'practice_records', COUNT(*) FROM practice_records
UNION ALL
SELECT 'mistake_tags', COUNT(*) FROM mistake_tags
UNION ALL
SELECT 'student_profiles', COUNT(*) FROM student_profiles;
