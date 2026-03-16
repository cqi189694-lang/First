# utils/exceptions.py
from fastapi import HTTPException, status


class MistakeNotFoundError(HTTPException):
    """错题不存在异常"""
    def __init__(self, mistake_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"错题 ID {mistake_id} 不存在"
        )


class LLMServiceError(HTTPException):
    """LLM服务异常"""
    def __init__(self, message: str = "LLM服务调用失败"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=message
        )


class AnalysisNotFoundError(HTTPException):
    """分析结果不存在异常"""
    def __init__(self, mistake_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"错题 ID {mistake_id} 尚未进行分析"
        )


class StudentProfileNotFoundError(HTTPException):
    """学生画像不存在异常"""
    def __init__(self, student_id: int, knowledge_point: str = None):
        detail = f"学生 ID {student_id}"
        if knowledge_point:
            detail += f" 在知识点 {knowledge_point} 的画像不存在"
        else:
            detail += " 的画像不存在"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )

