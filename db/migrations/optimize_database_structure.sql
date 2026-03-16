-- 数据库结构优化迁移脚本
-- 优化目标：统一用户模型、完善外键关联、简化多对多关系

-- ============================================
-- 1. 备份原 students 表数据
-- ============================================
CREATE TABLE IF NOT EXISTS students_backup AS SELECT * FROM students;

-- ============================================
-- 2. 扩展 users 表（添加学生相关字段）
-- ============================================
ALTER TABLE users 
ADD COLUMN role VARCHAR(20) DEFAULT 'student' COMMENT '角色: student/teacher/admin',
ADD COLUMN name VARCHAR(100) COMMENT '显示名称/真实姓名',
ADD COLUMN grade VARCHAR(20) COMMENT '年级',
ADD COLUMN class_name VARCHAR(50) COMMENT '班级',
ADD COLUMN is_active INT DEFAULT 1 COMMENT '是否激活: 0/1',
ADD COLUMN last_login_at DATETIME COMMENT '最后登录时间';

-- 从 students 表迁移数据到 users 表
-- 假设 students.id 对应 users.id（需要手动调整）
UPDATE users u 
JOIN students s ON u.id = s.id 
SET u.name = s.name,
    u.role = 'student';

-- ============================================
-- 3. 修改 mistakes 表（添加 user_id 关联）
-- ============================================
ALTER TABLE mistakes 
ADD COLUMN user_id INT COMMENT '关联用户ID';

-- 创建索引
CREATE INDEX idx_mistake_user ON mistakes(user_id);

-- ============================================
-- 4. 修改 student_profiles 表（student_id -> user_id）
-- ============================================
-- 先添加新列
ALTER TABLE student_profiles 
ADD COLUMN user_id INT COMMENT '关联用户ID';

-- 迁移数据（student_id -> user_id）
UPDATE student_profiles SET user_id = student_id;

-- 删除旧索引，创建新索引
DROP INDEX idx_student_knowledge ON student_profiles;
CREATE UNIQUE INDEX idx_user_knowledge ON student_profiles(user_id, knowledge_point);

-- 删除旧列（确认数据迁移成功后执行）
-- ALTER TABLE student_profiles DROP COLUMN student_id;

-- ============================================
-- 5. 修改 practice_records 表（student_id -> user_id）
-- ============================================
ALTER TABLE practice_records 
ADD COLUMN user_id INT COMMENT '关联用户ID';

UPDATE practice_records SET user_id = student_id;

CREATE INDEX idx_record_user ON practice_records(user_id);

-- ============================================
-- 6. 创建错题标签表
-- ============================================
CREATE TABLE IF NOT EXISTS mistake_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '创建者用户ID',
    name VARCHAR(50) NOT NULL COMMENT '标签名',
    color VARCHAR(20) DEFAULT '#409eff' COMMENT '标签颜色',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tag_user_name (user_id, name),
    INDEX idx_tag_user (user_id)
) COMMENT='错题标签表';

-- ============================================
-- 7. 创建错题-标签关联表（多对多）
-- ============================================
CREATE TABLE IF NOT EXISTS mistake_tag_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mistake_id INT NOT NULL COMMENT '错题ID',
    tag_id INT NOT NULL COMMENT '标签ID',
    note TEXT COMMENT '备注',
    review_count INT DEFAULT 0 COMMENT '复习次数',
    last_reviewed_at DATETIME COMMENT '上次复习时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_mistake_tag (mistake_id, tag_id),
    INDEX idx_item_mistake (mistake_id),
    INDEX idx_item_tag (tag_id)
) COMMENT='错题-标签关联表';

-- ============================================
-- 8. 扩展 practices 表
-- ============================================
ALTER TABLE practices 
ADD COLUMN correct_answer VARCHAR(500) COMMENT '标准答案',
ADD COLUMN answer_explanation TEXT COMMENT '答案解析';

-- ============================================
-- 9. 添加外键约束（可选，生产环境建议添加）
-- ============================================
-- ALTER TABLE mistakes ADD CONSTRAINT fk_mistake_user 
--     FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
-- 
-- ALTER TABLE student_profiles ADD CONSTRAINT fk_profile_user 
--     FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
-- 
-- ALTER TABLE practice_records ADD CONSTRAINT fk_record_user 
--     FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
-- 
-- ALTER TABLE mistake_tags ADD CONSTRAINT fk_tag_user 
--     FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
-- 
-- ALTER TABLE mistake_tag_items ADD CONSTRAINT fk_item_mistake 
--     FOREIGN KEY (mistake_id) REFERENCES mistakes(id) ON DELETE CASCADE;
-- 
-- ALTER TABLE mistake_tag_items ADD CONSTRAINT fk_item_tag 
--     FOREIGN KEY (tag_id) REFERENCES mistake_tags(id) ON DELETE CASCADE;

-- ============================================
-- 10. 清理（确认无误后执行）
-- ============================================
-- DROP TABLE students;
-- DROP TABLE mistake_collections;
-- DROP TABLE mistake_collection_items;
