-- 扩展学生画像表，添加更多维度
ALTER TABLE student_profiles 
ADD COLUMN IF NOT EXISTS practice_count INT DEFAULT 0 COMMENT '练习次数',
ADD COLUMN IF NOT EXISTS correct_count INT DEFAULT 0 COMMENT '正确次数',
ADD COLUMN IF NOT EXISTS wrong_count INT DEFAULT 0 COMMENT '错误次数',
ADD COLUMN IF NOT EXISTS streak_count INT DEFAULT 0 COMMENT '连续正确/错误次数（正数为连续正确，负数为连续错误）',
ADD COLUMN IF NOT EXISTS last_practice_at DATETIME COMMENT '最近练习时间',
ADD COLUMN IF NOT EXISTS error_patterns JSON COMMENT '常见错误模式统计',
ADD COLUMN IF NOT EXISTS mastery_history JSON COMMENT '掌握度历史记录（用于绘制学习曲线）';

-- 创建索引优化查询
CREATE INDEX IF NOT EXISTS idx_profile_last_practice ON student_profiles(last_practice_at);
CREATE INDEX IF NOT EXISTS idx_profile_mastery ON student_profiles(mastery_score);
