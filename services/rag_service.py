from typing import List
from sqlalchemy.orm import Session

from ai.rag import search_similar_questions, search_similar_questions_with_embedding
from models.models import Practice
from utils.logger import logger


class RagService:
    """
    RAG相似题检索服务。
    """

    async def search_similar(
        self,
        db: Session,
        *,
        mistake_id: int,
        limit: int = 5,
        use_embedding: bool = False
    ) -> List[Practice]:
        """
        根据错题检索相似题目。
        """
        try:
            if use_embedding:
                return await search_similar_questions_with_embedding(db, mistake_id, limit)
            return search_similar_questions(db, mistake_id, limit)
        except Exception as exc:
            logger.error(f"相似题检索失败: {exc}")
            return []
