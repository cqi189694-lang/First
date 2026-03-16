# api/rag.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from db.deps import get_db
from models.models import Mistake
from schemas.base import PracticeOut
from services.rag_service import RagService
from utils.exceptions import MistakeNotFoundError
from utils.logger import logger
from utils.auth import get_current_user

router = APIRouter(prefix="/rag", tags=["RAG"], dependencies=[Depends(get_current_user)])
service = RagService()


@router.get("/similar/{mistake_id}", response_model=list[PracticeOut])
async def get_similar_questions(
    mistake_id: int,
    limit: int = Query(5, ge=1, le=20, description="Number of similar questions"),
    use_embedding: bool = Query(False, description="Use vector embedding search"),
    db: Session = Depends(get_db),
):
    """
    Retrieve similar questions for a mistake via the RAG service.
    """
    try:
        if not db.get(Mistake, mistake_id):
            raise MistakeNotFoundError(mistake_id)

        return await service.search_similar(
            db,
            mistake_id=mistake_id,
            limit=limit,
            use_embedding=use_embedding,
        )
    except MistakeNotFoundError as exc:
        raise exc
    except Exception as exc:
        logger.error(f"RAG search failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="RAG search failed",
        )

