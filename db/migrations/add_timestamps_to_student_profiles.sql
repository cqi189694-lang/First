-- 为学生画像表添加时间戳字段
-- 如果字段已存在，会报错但不会影响数据

-- 添加 created_at 字段
ALTER TABLE student_profiles 
ADD COLUMN IF NOT EXISTS created_at DATETIME DEFAULT CURRENT_TIMESTAMP;

-- 添加 updated_at 字段
ALTER TABLE student_profiles 
ADD COLUMN IF NOT EXISTS updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

-- 注意：MySQL 5.7+ 不支持 IF NOT EXISTS，需要使用以下方式：
-- 先检查字段是否存在，如果不存在则添加

-- MySQL 方式（需要手动执行）：
-- ALTER TABLE student_profiles ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP;
-- ALTER TABLE student_profiles ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

