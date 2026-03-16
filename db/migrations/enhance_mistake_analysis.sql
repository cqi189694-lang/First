-- 扩展错题分析表结构，支持完整的分析详情存储

-- 添加分析详情字段
ALTER TABLE mistakes 
ADD COLUMN main_cause_tag VARCHAR(50) COMMENT '主要原因标签',
ADD COLUMN main_cause_detail TEXT COMMENT '主要原因详情',
ADD COLUMN main_cause_confidence FLOAT COMMENT '主要原因置信度';

-- 添加分层诊断字段
ALTER TABLE mistakes 
ADD COLUMN layer_concept TEXT COMMENT '概念层问题(JSON数组)',
ADD COLUMN layer_method TEXT COMMENT '方法层问题(JSON数组)',
ADD COLUMN layer_step TEXT COMMENT '步骤层问题(JSON数组)',
ADD COLUMN layer_bias TEXT COMMENT '偏差层问题(JSON数组)';

-- 添加干预建议字段
ALTER TABLE mistakes 
ADD COLUMN interventions TEXT COMMENT '干预建议列表(JSON)';

-- 添加趋势追踪字段
ALTER TABLE mistakes 
ADD COLUMN trace_trend VARCHAR(20) COMMENT '趋势: improving/stable/declining/critical',
ADD COLUMN trace_note TEXT COMMENT '趋势备注';

-- 创建索引优化查询性能
CREATE INDEX idx_mistake_knowledge ON mistakes(knowledge_point);
CREATE INDEX idx_mistake_error_type ON mistakes(error_type);
CREATE INDEX idx_mistake_created ON mistakes(created_at);
CREATE INDEX idx_mistake_main_cause ON mistakes(main_cause_tag);
CREATE INDEX idx_mistake_trace_trend ON mistakes(trace_trend);
