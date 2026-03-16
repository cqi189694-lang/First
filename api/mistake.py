# api/mistake.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from services.mistake_service import MistakeService
from schemas.base import MistakeCreate, MistakeOut, MistakeListResponse
from db.deps import get_db
from utils.logger import logger
from utils.auth import get_current_user
from models.models import Student

router = APIRouter(prefix="/mistake", tags=["错题管理"], dependencies=[Depends(get_current_user)])
service = MistakeService()


@router.post("/", response_model=MistakeOut, status_code=status.HTTP_201_CREATED)
def create_mistake(
    data: MistakeCreate,
    student_id: int = Query(..., description="学生ID"),
    db: Session = Depends(get_db)
):
    """
    创建错题记录
    
    - **question**: 题目内容
    - **correct_answer**: 正确答案
    - **student_answer**: 学生答案
    - **student_id**: 学生ID（URL参数）
    """
    try:
        return service.create_mistake(db, data, student_id=student_id)
    except Exception as e:
        logger.error(f"创建错题失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建错题失败"
        )


@router.get("/", response_model=MistakeListResponse)
def get_mistake_list(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量，最大100"),
    knowledge_point: Optional[str] = Query(None, description="知识点筛选"),
    error_type: Optional[str] = Query(None, description="错误类型筛选"),
    has_analysis: Optional[bool] = Query(None, description="是否已分析（true/false）"),
    search: Optional[str] = Query(None, description="搜索关键词（在题目、答案中搜索）"),
    db: Session = Depends(get_db)
):
    """
    获取错题列表（支持分页和筛选）
    
    - **page**: 页码，从1开始
    - **page_size**: 每页数量，最大100
    - **knowledge_point**: 知识点筛选（可选）
    - **error_type**: 错误类型筛选（可选）
    - **has_analysis**: 是否已分析（可选，true/false）
    - **search**: 搜索关键词（可选，在题目、答案中搜索）
    
    返回包含错题列表和分页信息的响应
    """
    try:
        mistakes, total = service.get_mistake_list(
            db=db,
            page=page,
            page_size=page_size,
            knowledge_point=knowledge_point,
            error_type=error_type,
            has_analysis=has_analysis,
            search=search
        )
        
        return MistakeListResponse(
            items=mistakes,
            total=total,
            page=page,
            page_size=page_size
        )
    except Exception as e:
        logger.error(f"获取错题列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取错题列表失败"
        )


@router.get("/{mistake_id}", response_model=MistakeOut)
def get_mistake(
    mistake_id: int,
    db: Session = Depends(get_db)
):
    """
    获取错题详情
    
    - **mistake_id**: 错题ID
    """
    mistake = service.get_mistake(db, mistake_id)
    
    # 查询学生姓名
    student = db.query(Student).filter(Student.id == mistake.student_id).first()
    
    # 格式化分析结果
    analysis_result = service._format_analysis_result(mistake)
    
    # 构建返回数据
    result = {
        "id": mistake.id,
        "student_id": mistake.student_id,
        "student_name": student.name if student else None,
        "question": mistake.question,
        "correct_answer": mistake.correct_answer,
        "student_answer": mistake.student_answer,
        "knowledge_point": analysis_result["knowledge_point"],
        "error_type": analysis_result["error_type"],
        "analysis": analysis_result["analysis"],
        "analysis_detail": analysis_result["analysis_detail"],
        "confidence": analysis_result["confidence"],
        "created_at": mistake.created_at,
        "updated_at": mistake.updated_at
    }
    return result
