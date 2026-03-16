# ai/rag.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from models.models import Practice, Mistake
from config import settings
from utils.logger import logger


def search_similar_questions(
    db: Session,
    mistake_id: int,
    limit: int = 5
) -> List[Practice]:
    """
    基于关键词和知识点搜索相似题目（简化版RAG）
    
    如果启用了完整的RAG功能（向量数据库），可以扩展为基于语义相似度的搜索
    
    Args:
        db: 数据库会话
        mistake_id: 错题ID
        limit: 返回结果数量限制
        
    Returns:
        相似题目列表
    """
    try:
        # 获取错题信息
        mistake = db.query(Mistake).filter(Mistake.id == mistake_id).first()
        if not mistake:
            logger.warning(f"错题 {mistake_id} 不存在")
            return []
        
        # 如果没有知识点信息，使用关键词匹配
        if mistake.knowledge_point:
            # 优先根据知识点匹配
            practices = (
                db.query(Practice)
                .filter(Practice.knowledge_point == mistake.knowledge_point)
                .limit(limit)
                .all()
            )
            
            if practices:
                logger.info(f"基于知识点 '{mistake.knowledge_point}' 找到 {len(practices)} 道相似题目")
                return practices
        
        # 如果没有知识点，尝试从题目中提取关键词进行模糊匹配
        # 这里使用简单的关键词匹配（可以后续升级为向量搜索）
        question_keywords = _extract_keywords(mistake.question)
        
        if question_keywords:
            # 使用OR条件匹配关键词
            filters = [Practice.question.contains(keyword) for keyword in question_keywords[:3]]  # 最多使用3个关键词
            practices = (
                db.query(Practice)
                .filter(or_(*filters))
                .limit(limit)
                .all()
            )
            
            if practices:
                logger.info(f"基于关键词匹配找到 {len(practices)} 道相似题目")
                return practices
        
        # 如果都没有匹配到，返回空列表
        logger.info(f"未找到相似题目")
        return []
        
    except Exception as e:
        logger.error(f"搜索相似题目时发生错误: {str(e)}")
        return []


def _extract_keywords(text: str) -> List[str]:
    """
    从文本中提取关键词（简化版）
    
    在实际应用中，可以使用jieba等分词工具，或使用LLM提取关键词
    """
    # 简单的关键词提取（可以根据实际需求改进）
    # 移除常见停用词
    stop_words = {"的", "了", "是", "在", "和", "有", "就", "不", "也", "与", "或", "及"}
    
    # 简单的分词（可以后续使用jieba等工具）
    keywords = []
    # 这里只是示例，实际应该使用更智能的分词方法
    words = text.split()
    for word in words:
        if len(word) > 1 and word not in stop_words:
            keywords.append(word)
    
    return keywords[:5]  # 最多返回5个关键词


async def search_similar_questions_with_embedding(
    db: Session,
    mistake_id: int,
    limit: int = 5
) -> List[Practice]:
    """
    使用向量嵌入进行语义相似度搜索（需要启用完整的RAG功能）
    
    这个函数需要：
    1. 向量数据库（如Chroma、FAISS、Milvus等）
    2. 嵌入模型（如sentence-transformers）
    3. 题目的向量表示
    
    目前返回空列表，等待完整实现
    """
    if not settings.ENABLE_RAG:
        logger.debug("RAG功能未启用，使用关键词匹配")
        return search_similar_questions(db, mistake_id, limit)
    
    # TODO: 实现向量搜索
    # 1. 获取错题的向量表示
    # 2. 在向量数据库中搜索最相似的题目
    # 3. 返回结果
    logger.warning("向量搜索功能尚未实现")
    return []
