-- ============================================
-- 数据库结构回滚：分离 users 和 students 表
-- 建立一对多关系
-- ============================================

-- 1. 创建新的 students 表（如果原表已删除则重建）
CREATE TABLE IF NOT EXISTS students (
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
    UNIQUE KEY idx_student_user_name (user_id, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- 2. 迁移数据：从 users 表提取学生信息到 students 表
-- 注意：这会为每个原来的 user 创建一条 student 记录
INSERT INTO students (user_id, name, grade, class_name, is_active)
SELECT 
    id as user_id,
    COALESCE(name, username) as name,
    grade,
    class_name,
    is_active
FROM users
WHERE role = 'student' OR name IS NOT NULL;

-- 3. 修改 users 表结构（移除学生字段，改为 user_type）
ALTER TABLE users 
    DROP COLUMN IF EXISTS role,
    DROP COLUMN IF EXISTS name,
    DROP COLUMN IF EXISTS grade,
    DROP COLUMN IF EXISTS class_name,
    ADD COLUMN user_type VARCHAR(20) DEFAULT 'parent' COMMENT '用户类型: parent家长/teacher教师/admin管理员';

-- 4. 修改 mistakes 表：user_id -> student_id
ALTER TABLE mistakes 
    DROP FOREIGN KEY IF EXISTS fk_mistakes_user,
    DROP COLUMN IF EXISTS user_id;

ALTER TABLE mistakes 
    ADD COLUMN student_id INT NOT NULL COMMENT '关联的学生ID',
    ADD INDEX idx_mistake_student (student_id),
    ADD CONSTRAINT fk_mistakes_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 5. 修改 practice_records 表：user_id -> student_id
ALTER TABLE practice_records 
    DROP FOREIGN KEY IF EXISTS fk_practice_user,
    DROP COLUMN IF EXISTS user_id;

ALTER TABLE practice_records 
    ADD COLUMN student_id INT NOT NULL COMMENT '关联的学生ID',
    ADD INDEX idx_practice_student (student_id),
    ADD CONSTRAINT fk_practice_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 6. 修改 mistake_tags 表：user_id -> student_id
ALTER TABLE mistake_tags 
    DROP FOREIGN KEY IF EXISTS fk_tags_user,
    DROP COLUMN IF EXISTS user_id;

ALTER TABLE mistake_tags 
    ADD COLUMN student_id INT NOT NULL COMMENT '关联的学生ID',
    ADD INDEX idx_tag_student (student_id),
    ADD CONSTRAINT fk_tags_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 7. 修改 student_profiles 表：user_id -> student_id
ALTER TABLE student_profiles 
    DROP FOREIGN KEY IF EXISTS fk_profile_user,
    DROP COLUMN IF EXISTS user_id;

ALTER TABLE student_profiles 
    ADD COLUMN student_id INT NOT NULL COMMENT '关联的学生ID',
    ADD INDEX idx_profile_student (student_id),
    ADD CONSTRAINT fk_profile_student FOREIGN KEY (student_id) REFERENCES students(id);

-- 8. 删除旧的索引（如果存在）
DROP INDEX IF EXISTS idx_mistake_user ON mistakes;
DROP INDEX IF EXISTS idx_practice_user ON practice_records;
DROP INDEX IF EXISTS idx_tag_user ON mistake_tags;
DROP INDEX IF EXISTS idx_profile_user ON student_profiles;
DROP INDEX IF EXISTS idx_tag_user_name ON mistake_tags;
DROP INDEX IF EXISTS idx_user_knowledge ON student_profiles;

-- 9. 创建新的唯一索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_tag_student_name ON mistake_tags(student_id, name);
CREATE UNIQUE INDEX IF NOT EXISTS idx_profile_student_knowledge ON student_profiles(student_id, knowledge_point);

-- 10. 添加外键约束（users -> students）
ALTER TABLE students 
    ADD CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id);

-- ============================================
-- 完成！现在的关系：
-- users 1:N students
-- students 1:N mistakes
-- students 1:N practice_records
-- students 1:N mistake_tags
-- students 1:N student_profiles
-- ============================================
