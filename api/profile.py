# api/profile.py
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from db.deps import get_db
from services.profile_service import ProfileService
from utils.logger import logger
from utils.auth import get_current_user

router = APIRouter(prefix="/profile", tags=["学生画像"], dependencies=[Depends(get_current_user)])
service = ProfileService()


@router.get("/{student_id}")
def get_student_profiles(
    student_id: int,
    knowledge_point: Optional[str] = Query(None, description="知识点（可选，用于筛选）"),
    db: Session = Depends(get_db)
):
    """
    获取学生画像（包含完整统计信息）
    
    - **student_id**: 学生ID
    - **knowledge_point**: 知识点（可选，用于筛选特定知识点）
    
    返回包含掌握度、练习次数、正确率、学习趋势等完整信息
    """
    try:
        return service.get_profiles(db, student_id=student_id, knowledge_point=knowledge_point)
    except Exception as e:
        logger.error(f"获取学生画像失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取学生画像失败"
        )


@router.post("/update")
def update_mastery(
    student_id: int = Query(..., description="学生ID"),
    knowledge_point: str = Query(..., description="知识点"),
    is_correct: bool = Query(..., description="是否正确"),
    difficulty: str = Query("medium", description="题目难度 (easy/medium/hard)"),
    error_type: Optional[str] = Query(None, description="错误类型（答错时记录）"),
    db: Session = Depends(get_db)
):
    """
    智能更新学生知识点掌握度
    
    - **student_id**: 学生ID
    - **knowledge_point**: 知识点
    - **is_correct**: 是否答对
    - **difficulty**: 题目难度（影响分值变化）
    - **error_type**: 错误类型（可选，用于分析错误模式）
    
    系统会综合考虑难度、连续正确/错误、时间衰减等因素计算新掌握度
    """
    try:
        profile = service.update_mastery(
            db,
            student_id=student_id,
            knowledge_point=knowledge_point,
            is_correct=is_correct,
            difficulty=difficulty,
            error_type=error_type
        )
        return {
            "message": "掌握度更新成功",
            "student_id": profile.student_id,
            "knowledge_point": profile.knowledge_point,
            "mastery_score": profile.mastery_score,
            "practice_count": profile.practice_count,
            "streak_count": profile.streak_count
        }
    except Exception as e:
        logger.error(f"更新掌握度失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新掌握度失败"
        )


@router.get("/{student_id}/learning-curve")
def get_learning_curve(
    student_id: int,
    knowledge_point: str = Query(..., description="知识点"),
    db: Session = Depends(get_db)
):
    """
    获取学习曲线数据
    
    返回该知识点下的掌握度变化趋势、练习记录等
    """
    try:
        curve = service.get_learning_curve(db, student_id, knowledge_point)
        if not curve:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到该知识点的学习记录"
            )
        return curve
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取学习曲线失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取学习曲线失败"
        )


@router.get("/{student_id}/weak-points")
def get_weak_points(
    student_id: int,
    limit: int = Query(5, ge=1, le=20, description="返回数量限制"),
    db: Session = Depends(get_db)
):
    """
    获取学生的薄弱知识点
    
    返回掌握度低于60分且有过练习记录的知识点列表
    """
    try:
        return service.get_weak_points(db, student_id, limit)
    except Exception as e:
        logger.error(f"获取薄弱知识点失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取薄弱知识点失败"
        )


@router.get("/{student_id}/stats")
def get_overall_stats(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    获取学生整体学习统计
    
    包含总知识点数、平均掌握度、总练习次数、整体正确率、各等级知识点数量
    """
    try:
        return service.get_overall_stats(db, student_id)
    except Exception as e:
        logger.error(f"获取整体统计失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取整体统计失败"
        )


