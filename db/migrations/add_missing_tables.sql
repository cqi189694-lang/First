-- 补充数据库缺失的表和关联关系

-- 1. 添加错题与学生关联（如果还没有）
-- 检查是否已有 student_id 字段
SET @exist := (SELECT COUNT(*) FROM information_schema.columns 
               WHERE table_name = 'mistakes' AND column_name = 'student_id');
               
SET @sql := IF(@exist = 0, 
    'ALTER TABLE mistakes ADD COLUMN student_id INT COMMENT "关联学生ID", ADD INDEX idx_mistake_student (student_id)',
    'SELECT "student_id already exists"');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 2. 练习题库添加标准答案
ALTER TABLE practices 
ADD COLUMN correct_answer VARCHAR(500) COMMENT "标准答案",
ADD COLUMN answer_explanation TEXT COMMENT "答案解析";

-- 3. 创建练习记录表（学生做题历史）
CREATE TABLE IF NOT EXISTS practice_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL COMMENT "学生ID",
    practice_id INT COMMENT "题库题目ID（如果是系统推荐题）",
    mistake_id INT COMMENT "关联错题ID（如果是错题重做）",
    question TEXT NOT NULL COMMENT "题目内容",
    student_answer VARCHAR(500) COMMENT "学生答案",
    correct_answer VARCHAR(500) COMMENT "正确答案",
    is_correct BOOLEAN COMMENT "是否正确",
    knowledge_point VARCHAR(100) COMMENT "知识点",
    error_type VARCHAR(50) COMMENT "错误类型（如果做错）",
    time_spent INT COMMENT "用时（秒）",
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_record_student (student_id),
    INDEX idx_record_practice (practice_id),
    INDEX idx_record_mistake (mistake_id),
    INDEX idx_record_created (created_at)
) COMMENT="学生练习记录表";

-- 4. 创建错题本表（组织错题）
CREATE TABLE IF NOT EXISTS mistake_collections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL COMMENT "学生ID",
    name VARCHAR(100) NOT NULL COMMENT "错题本名称",
    description TEXT COMMENT "描述",
    knowledge_point VARCHAR(100) COMMENT "关联知识点（可选）",
    is_default BOOLEAN DEFAULT FALSE COMMENT "是否默认错题本",
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_collection_student (student_id),
    INDEX idx_collection_knowledge (knowledge_point)
) COMMENT="错题本表";

-- 5. 创建错题-错题本关联表
CREATE TABLE IF NOT EXISTS mistake_collection_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    collection_id INT NOT NULL COMMENT "错题本ID",
    mistake_id INT NOT NULL COMMENT "错题ID",
    note TEXT COMMENT "学生备注",
    review_count INT DEFAULT 0 COMMENT "复习次数",
    last_reviewed_at DATETIME COMMENT "上次复习时间",
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_collection_mistake (collection_id, mistake_id),
    INDEX idx_item_collection (collection_id),
    INDEX idx_item_mistake (mistake_id)
) COMMENT="错题本-错题关联表";

-- 6. 创建学习会话表（记录学习时段）
CREATE TABLE IF NOT EXISTS study_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL COMMENT "学生ID",
    session_type VARCHAR(20) COMMENT "类型: practice/analysis/review",
    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    end_time DATETIME COMMENT "结束时间",
    duration_minutes INT COMMENT "持续时长（分钟）",
    mistakes_count INT DEFAULT 0 COMMENT "分析错题数",
    practices_count INT DEFAULT 0 COMMENT "练习题数",
    knowledge_points JSON COMMENT "涉及的知识点",
    INDEX idx_session_student (student_id),
    INDEX idx_session_time (start_time)
) COMMENT="学习会话记录";
