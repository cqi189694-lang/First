# api/analyze.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.deps import get_db
from services.mistake_service import MistakeService
from schemas.base import AnswerSchema
from utils.logger import logger
from utils.auth import get_current_user
from utils.exceptions import MistakeNotFoundError, LLMServiceError

router = APIRouter(prefix="/analyze", tags=["错题分析"], dependencies=[Depends(get_current_user)])
service = MistakeService()


@router.post("/{mistake_id}", response_model=AnswerSchema)
async def analyze_mistake(
    mistake_id: int,
    db: Session = Depends(get_db)
):
    """
    分析错题
    
    使用大模型分析错题，返回：
    - **knowledge_point**: 错误知识点
    - **error_type**: 错误类型
    - **analysis**: 详细分析
    - **confidence**: 分析置信度
    """
    try:
        return service.analyze_mistake(db, mistake_id)
    except MistakeNotFoundError as e:
        raise e
    except LLMServiceError as e:
        raise e
    except Exception as e:
        logger.error(f"分析错题 {mistake_id} 时发生未知错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="分析错题失败"
        )

