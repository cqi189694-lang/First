from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Index, ForeignKey
from sqlalchemy.sql import func
from db.session import Base


# 登录账号表（只存认证信息）
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    # 用户类型：parent/teacher/admin
    user_type = Column(String(20), default="parent", nullable=False, comment='用户类型: parent家长/teacher教师/admin管理员')
    
    # 状态
    is_active = Column(Integer, default=1)  # 0/1
    last_login_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # 索引
    __table_args__ = (
        Index('idx_user_type', 'user_type'),
        Index('idx_user_active', 'is_active'),
    )


# 学生信息表（与 users 一对多关联）
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment='关联的登录账号')
    
    # 学生基本信息
    name = Column(String(100), nullable=False, index=True, comment='学生姓名')
    student_no = Column(String(50), comment='学号')
    grade = Column(String(20), comment='年级')
    class_name = Column(String(50), comment='班级')
    
    # 状态
    is_active = Column(Integer, default=1)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # 索引：一个账号下的学生姓名不能重复
    __table_args__ = (
        Index('idx_student_user', 'user_id'),
        Index('idx_student_user_name', 'user_id', 'name', unique=True),
    )





# 诊断记录
class Mistake(Base):
    __tablename__ = "mistakes"

    id = Column(Integer, primary_key=True, index=True)
    
    # 关联学生（谁犯的错）
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    
    question = Column(Text, nullable=False)
    correct_answer = Column(String(500), nullable=False)  # 扩大长度限制
    student_answer = Column(String(500), nullable=False)  # 扩大长度限制

    # —— AI 基础分析结果 ——
    knowledge_point = Column(String(500), index=True)  # 错误知识点
    error_type = Column(String(500), index=True)       # 错误类型标签
    analysis = Column(Text)                            # 详细分析文本
    confidence = Column(Float)                         # 置信度 0-1
    
    # —— 分析详情结构化存储 ——
    analysis_detail = Column(Text)                     # 完整JSON详情
    main_cause_tag = Column(String(500))              # 主要原因标签
    main_cause_detail = Column(Text)                  # 主要原因详情
    main_cause_confidence = Column(Float)             # 主要原因置信度
    
    # —— 分层诊断结果 ——
    layer_concept = Column(Text)                      # 概念层问题(JSON数组)
    layer_method = Column(Text)                       # 方法层问题(JSON数组)
    layer_step = Column(Text)                         # 步骤层问题(JSON数组)
    layer_bias = Column(Text)                         # 偏差层问题(JSON数组)
    
    # —— 干预建议 ——
    interventions = Column(Text)                      # 干预建议列表(JSON)
    
    # —— 趋势追踪 ——
    trace_trend = Column(Text)                        # 趋势: improving/stable/declining/critical
    trace_note = Column(Text)                         # 趋势备注

    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # 索引优化
    __table_args__ = (
        Index('idx_mistake_student', 'student_id'),
        Index('idx_mistake_knowledge', 'knowledge_point'),
        Index('idx_mistake_error_type', 'error_type'),
        Index('idx_mistake_created', 'created_at'),
    )


# 错题标签表（简化错题本概念，使用标签系统）
class MistakeTag(Base):
    """错题标签 - 一个错题可以有多个标签"""
    __tablename__ = "mistake_tags"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True)  # 标签名：如"重点复习","已掌握","考前看"
    color = Column(String(20), default="#409eff")  # 标签颜色
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# 错题-标签关联表（多对多）
class MistakeTagItem(Base):
    """错题和标签的关联"""
    __tablename__ = "mistake_tag_items"
    
    id = Column(Integer, primary_key=True, index=True)
    mistake_id = Column(Integer, ForeignKey("mistakes.id"), nullable=False, index=True)
    tag_id = Column(Integer, ForeignKey("mistake_tags.id"), nullable=False, index=True)
    note = Column(Text)  # 备注
    review_count = Column(Integer, default=0)  # 复习次数
    last_reviewed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 唯一约束：一个错题不能有重复标签
    __table_args__ = (
        Index('idx_mistake_tag', 'mistake_id', 'tag_id', unique=True),
    )


# 题库资源
class Practice(Base):
    __tablename__ = "practices"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    knowledge_point = Column(String(100), index=True)  # 添加索引以便查询
    difficulty = Column(String(20), index=True)  # easy / medium / hard
    
    # 添加复合索引以便快速查询
    __table_args__ = (
        Index('idx_knowledge_difficulty', 'knowledge_point', 'difficulty'),
    )


# 学生画像
class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    knowledge_point = Column(String(100), nullable=False)
    mastery_score = Column(Float, default=50.0, nullable=False)
    
    # 练习统计
    practice_count = Column(Integer, default=0)  # 总练习次数
    correct_count = Column(Integer, default=0)   # 正确次数
    wrong_count = Column(Integer, default=0)     # 错误次数
    streak_count = Column(Integer, default=0)    # 连续正确/错误次数
    last_practice_at = Column(DateTime(timezone=True))  # 最近练习时间
    
    # 学习分析
    error_patterns = Column(Text)  # JSON格式存储常见错误模式
    mastery_history = Column(Text)  # JSON格式存储掌握度历史
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # 添加唯一索引，确保每个学生在同一知识点只有一条记录
    __table_args__ = (
        Index('idx_profile_student_knowledge', 'student_id', 'knowledge_point', unique=True),
        Index('idx_profile_last_practice', 'last_practice_at'),
        Index('idx_profile_mastery', 'mastery_score'),
    )
