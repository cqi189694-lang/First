# api/practice.py
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from db.deps import get_db
from schemas.base import PracticeOut
from services.practice_service import PracticeService
from services.profile_service import ProfileService
from utils.logger import logger
from utils.auth import get_current_user
from utils.exceptions import MistakeNotFoundError

router = APIRouter(prefix="/practice", tags=["训练推荐"], dependencies=[Depends(get_current_user)])
practice_service = PracticeService()
profile_service = ProfileService()


@router.get("/recommend/{mistake_id}", response_model=list[PracticeOut])
def recommend_practice(
    mistake_id: int,
    student_id: int = Query(..., description="学生ID"),
    limit: int = Query(3, ge=1, le=20, description="推荐题目数量"),
    db: Session = Depends(get_db)
):
    """
    根据错题推荐训练题目
    
    - **mistake_id**: 错题ID
    - **student_id**: 学生ID
    - **limit**: 推荐题目数量（1-20）
    
    系统会根据学生的知识点掌握度推荐合适难度的题目
    """
    try:
        return practice_service.recommend(
            db,
            mistake_id=mistake_id,
            student_id=student_id,
            limit=limit
        )
    except MistakeNotFoundError as e:
        raise e
    except Exception as e:
        logger.error(f"推荐训练题目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="推荐训练题目失败"
        )


@router.post("/submit")
def submit_practice_result(
    student_id: int = Query(..., description="学生ID"),
    knowledge_point: str = Query(..., description="知识点"),
    is_correct: bool = Query(..., description="是否答对"),
    difficulty: str = Query("medium", description="题目难度"),
    error_type: Optional[str] = Query(None, description="错误类型"),
    db: Session = Depends(get_db)
):
    """
    提交练习结果并自动更新学生画像
    
    - **student_id**: 学生ID
    - **knowledge_point**: 知识点
    - **is_correct**: 是否答对
    - **difficulty**: 题目难度
    - **error_type**: 错误类型（可选）
    
    提交后会自动更新该知识点的掌握度、练习次数、正确率等统计信息
    """
    try:
        profile = profile_service.update_mastery(
            db,
            student_id=student_id,
            knowledge_point=knowledge_point,
            is_correct=is_correct,
            difficulty=difficulty,
            error_type=error_type
        )
        return {
            "message": "练习结果已记录，画像已更新",
            "student_id": profile.student_id,
            "knowledge_point": profile.knowledge_point,
            "mastery_score": profile.mastery_score,
            "practice_count": profile.practice_count,
            "accuracy": round(profile.correct_count / profile.practice_count * 100, 1) if profile.practice_count > 0 else 0,
            "streak_count": profile.streak_count
        }
    except Exception as e:
        logger.error(f"提交练习结果失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="提交练习结果失败"
        )
