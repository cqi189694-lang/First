from typing import List, Optional, Tuple
import math

from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import OllamaEmbeddings

from config import settings
from utils.logger import logger


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def find_best_match_with_embeddings(
    target: str,
    candidates: List[str],
    threshold: float
) -> Tuple[Optional[str], float]:
    if not target or not candidates or not settings.EMBEDDING_MODEL:
        return None, 0.0

    try:
        if settings.EMBEDDING_PROVIDER == "ollama":
            embedder = OllamaEmbeddings(
                model=settings.EMBEDDING_MODEL,
                base_url=settings.EMBEDDING_BASE_URL,
            )
        else:
            embedder = OpenAIEmbeddings(
                model=settings.EMBEDDING_MODEL,
                api_key=getattr(settings, "LLM_API_KEY", None),
                base_url=settings.LLM_BASE_URL,
                timeout=settings.LLM_TIMEOUT,
            )
        target_vec = embedder.embed_query(target)
        candidate_vecs = embedder.embed_documents(candidates)
    except Exception as exc:
        logger.warning(f"Embedding match failed: {exc}")
        return None, 0.0

    best_idx = -1
    best_score = 0.0
    for idx, vec in enumerate(candidate_vecs):
        score = _cosine_similarity(target_vec, vec)
        if score > best_score:
            best_score = score
            best_idx = idx

    if best_idx >= 0 and best_score >= threshold:
        return candidates[best_idx], best_score
    return None, best_score
