# schemas/base.py
import json
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
from typing import Optional, List
from datetime import datetime


class MistakeCreate(BaseModel):
    question: str = Field(..., min_length=1, description="题目内容")
    correct_answer: str = Field(..., min_length=1, description="正确答案")
    student_answer: str = Field(..., min_length=1, description="学生答案")


class MistakeOut(BaseModel):
    id: int
    student_id: int
    student_name: Optional[str] = None  # 学生姓名
    question: str
    correct_answer: str
    student_answer: str
    knowledge_point: Optional[str] = None
    error_type: Optional[str] = None
    analysis: Optional[str] = None
    analysis_detail: Optional[dict] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("analysis_detail", mode="before")
    @classmethod
    def parse_analysis_detail(cls, v):
        if v is None:
            return None
        if isinstance(v, (dict, list)):
            return v
        if isinstance(v, str):
            value = v.strip()
            if not value:
                return None
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return v


class PracticeOut(BaseModel):
    id: int
    question: str
    knowledge_point: Optional[str] = None
    difficulty: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class StudentProfileOut(BaseModel):
    id: int
    student_id: int
    student_name: Optional[str] = None
    knowledge_point: str
    mastery_score: float = Field(..., ge=0.0, le=100.0)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class StudentCreate(BaseModel):
    user_id: int = Field(..., ge=1, description="关联的登录账号ID")
    name: str = Field(..., min_length=1, max_length=100, description="学生姓名")
    student_no: Optional[str] = Field(None, max_length=50, description="学号")
    grade: Optional[str] = Field(None, max_length=20, description="年级")
    class_name: Optional[str] = Field(None, max_length=50, description="班级")


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="学生姓名")
    student_no: Optional[str] = Field(None, max_length=50, description="学号")
    grade: Optional[str] = Field(None, max_length=20, description="年级")
    class_name: Optional[str] = Field(None, max_length=50, description="班级")


class StudentOut(BaseModel):
    student_id: int
    user_id: int
    name: str
    student_no: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DiagnosisItem(BaseModel):
    tag: str = Field(..., description="错因标签")
    detail: str = Field(..., description="诊断详情")
    confidence: float = Field(..., ge=0.0, le=1.0, description="诊断置信度")
    evidence: List[str] = Field(default_factory=list, description="证据片段")


class DiagnosisLayers(BaseModel):
    concept: List[DiagnosisItem] = Field(default_factory=list, description="概念层诊断")
    method: List[DiagnosisItem] = Field(default_factory=list, description="方法层诊断")
    step: List[DiagnosisItem] = Field(default_factory=list, description="步骤层诊断")
    bias: List[DiagnosisItem] = Field(default_factory=list, description="思维偏差层诊断")


class InterventionItem(BaseModel):
    type: str = Field(..., description="干预类型")
    detail: str = Field(..., description="干预建议")
    target_tag: Optional[str] = Field(None, description="对应的错因标签")


class DiagnosisSchema(BaseModel):
    main_cause: DiagnosisItem = Field(..., description="主错因")
    secondary_causes: List[DiagnosisItem] = Field(default_factory=list, description="次错因")
    layers: DiagnosisLayers = Field(default_factory=DiagnosisLayers, description="分层诊断")
    interventions: List[InterventionItem] = Field(default_factory=list, description="干预建议")
    trace: Optional[dict] = Field(None, description="诊断追踪信息")


class AnswerSchema(BaseModel):
    knowledge_point: str = Field(..., max_length=100, description="错误知识点")
    error_type: str = Field(..., max_length=50, description="错误类型")
    analysis: str = Field(..., description="详细分析")
    confidence: float = Field(..., ge=0.0, le=1.0, description="置信度")
    
    analysis_detail: DiagnosisSchema = Field(..., description="Layered diagnosis detail")

    @field_validator('knowledge_point', 'error_type', 'analysis')
    @classmethod
    def validate_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('字段不能为空')
        return v.strip()


class GeneratedQuestionSchema(BaseModel):
    """AI生成的题目Schema"""
    question: str = Field(..., description="题目内容")
    knowledge_point: str = Field(..., max_length=100, description="知识点")
    difficulty: str = Field(..., description="难度等级：easy/medium/hard")
    
    @field_validator('question', 'knowledge_point', 'difficulty')
    @classmethod
    def validate_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('字段不能为空')
        return v.strip()
    
    @field_validator('difficulty')
    @classmethod
    def validate_difficulty(cls, v):
        v = v.strip().lower()
        if v not in ['easy', 'medium', 'hard']:
            raise ValueError('难度必须是 easy、medium 或 hard 之一')
        return v


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=128)


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=128)
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)

    @field_validator("password")
    @classmethod
    def validate_password_length(cls, v: str):
        if len(v.encode("utf-8")) > 72:
            raise ValueError("password too long (max 72 bytes)")
        return v


class SendEmailCodeRequest(BaseModel):
    email: EmailStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class MistakeListResponse(BaseModel):
    """错题列表响应"""
    items: List[MistakeOut] = Field(..., description="错题列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., ge=1, description="当前页码")
    page_size: int = Field(..., ge=1, description="每页数量")
    
    model_config = ConfigDict(from_attributes=True)


# ========== 标签相关 Schema ==========

class TagCreate(BaseModel):
    """创建标签"""
    name: str = Field(..., min_length=1, max_length=50, description="标签名称")
    color: str = Field(default="#409eff", max_length=20, description="标签颜色")


class TagUpdate(BaseModel):
    """更新标签"""
    name: Optional[str] = Field(None, min_length=1, max_length=50, description="标签名称")
    color: Optional[str] = Field(None, max_length=20, description="标签颜色")


class TagOut(BaseModel):
    """标签输出"""
    id: int
    name: str
    color: str
    created_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class TagItemOut(BaseModel):
    """错题标签关联输出"""
    id: int
    name: str
    color: str
    note: Optional[str] = None
    review_count: int = 0
    last_reviewed_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class AddTagToMistake(BaseModel):
    """给错题添加标签"""
    tag_id: int = Field(..., description="标签ID")
    note: str = Field(default="", description="备注")
