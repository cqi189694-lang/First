# utils/similarity.py
"""
字符串相似度计算工具
使用相似度来判断知识点是否匹配
"""
from difflib import SequenceMatcher


def similarity(a: str, b: str) -> float:
    """
    计算两个字符串的相似度
    
    Args:
        a: 第一个字符串
        b: 第二个字符串
        
    Returns:
        相似度值（0.0 到 1.0 之间）
        1.0 表示完全相同，0.0 表示完全不同
    """
    if not a or not b:
        return 0.0
    
    # 使用 SequenceMatcher 计算相似度
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def is_similar(a: str, b: str, threshold: float = 0.8) -> bool:
    """
    判断两个字符串是否相似（超过阈值）
    
    Args:
        a: 第一个字符串
        b: 第二个字符串
        threshold: 相似度阈值（默认0.8，即80%相似度）
        
    Returns:
        True 如果相似度 >= threshold，否则 False
    """
    return similarity(a, b) >= threshold


def find_best_match(target: str, candidates: list, threshold: float = 0.8) -> tuple:
    """
    在候选列表中查找与目标字符串最相似的一个
    
    Args:
        target: 目标字符串
        candidates: 候选字符串列表
        threshold: 相似度阈值
        
    Returns:
        (最相似的字符串, 相似度) 的元组，如果没有找到满足阈值的则返回 (None, 0.0)
    """
    if not candidates:
        return None, 0.0
    
    best_match = None
    best_score = 0.0
    
    for candidate in candidates:
        score = similarity(target, candidate)
        if score > best_score:
            best_score = score
            best_match = candidate
    
    if best_score >= threshold:
        return best_match, best_score
    else:
        return None, best_score

