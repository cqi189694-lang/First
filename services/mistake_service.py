# services/mistake_service.py
import json
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_

from db.curd import get_mistake_by_id, save_analysis
from ai.llm_client import LLMClient
from models.models import Mistake
from schemas.base import MistakeCreate
from utils.logger import logger
from utils.exceptions import MistakeNotFoundError, AnalysisNotFoundError


class MistakeService:
    def __init__(self):
        self.llm = LLMClient()

    def _parse_analysis_detail(self, value: Optional[str]) -> Optional[dict]:
        """解析分析详情JSON"""
        if not value:
            return None
        try:
            detail = json.loads(value)
            # 确保所有必要字段存在
            if isinstance(detail, dict):
                detail.setdefault('main_cause', {})
                detail.setdefault('secondary_causes', [])
                detail.setdefault('layers', {'concept': [], 'method': [], 'step': [], 'bias': []})
                detail.setdefault('interventions', [])
                detail.setdefault('trace', {'trend': 'stable', 'note': ''})
            return detail
        except json.JSONDecodeError:
            return None

    def _format_analysis_result(self, mistake: Mistake) -> dict:
        """格式化分析结果，确保前端能完整展示"""
        # 从独立字段构建analysis_detail（优先）或解析JSON
        analysis_detail = self._parse_analysis_detail(mistake.analysis_detail) or {}
        
        # 确保 main_cause 有所有必需字段
        if mistake.main_cause_tag:
            analysis_detail["main_cause"] = {
                "tag": mistake.main_cause_tag,
                "detail": mistake.main_cause_detail or "",
                "confidence": mistake.main_cause_confidence or 0.8,
                "evidence": []
            }
        
        # 确保 secondary_causes 存在
        if "secondary_causes" not in analysis_detail:
            analysis_detail["secondary_causes"] = []
        
        # 构建layers - 确保每个item都有evidence字段
        layers = {}
        if mistake.layer_concept:
            layers["concept"] = self._ensure_diagnosis_items(json.loads(mistake.layer_concept))
        if mistake.layer_method:
            layers["method"] = self._ensure_diagnosis_items(json.loads(mistake.layer_method))
        if mistake.layer_step:
            layers["step"] = self._ensure_diagnosis_items(json.loads(mistake.layer_step))
        if mistake.layer_bias:
            layers["bias"] = self._ensure_diagnosis_items(json.loads(mistake.layer_bias))
        if layers:
            analysis_detail["layers"] = layers
        
        # 确保 layers 有默认值
        if "layers" not in analysis_detail:
            analysis_detail["layers"] = {"concept": [], "method": [], "step": [], "bias": []}
        
        # 干预建议
        if mistake.interventions:
            analysis_detail["interventions"] = json.loads(mistake.interventions)
        if "interventions" not in analysis_detail:
            analysis_detail["interventions"] = []
        
        # 趋势追踪
        if mistake.trace_trend:
            analysis_detail["trace"] = {
                "trend": mistake.trace_trend,
                "note": mistake.trace_note
            }
        
        result = {
            "knowledge_point": mistake.knowledge_point,
            "error_type": mistake.error_type,
            "analysis": mistake.analysis,
            "confidence": mistake.confidence,
            "analysis_detail": analysis_detail
        }
        return result
    
    def _ensure_diagnosis_items(self, items: list) -> list:
        """确保诊断项有所有必需字段"""
        if not isinstance(items, list):
            return []
        result = []
        for item in items:
            if isinstance(item, dict):
                result.append({
                    "tag": item.get("tag", ""),
                    "detail": item.get("detail", ""),
                    "confidence": item.get("confidence", 0.8),
                    "evidence": item.get("evidence", [])
                })
        return result

    def create_mistake(
            self,
            db: Session,
            data: MistakeCreate,
            student_id: int = None
    ) -> Mistake:
        """
        创建错题记录
        
        Args:
            db: 数据库会话
            data: 错题创建数据
            student_id: 学生ID
            
        Returns:
            创建的错题对象
            
        Raises:
            SQLAlchemyError: 数据库操作失败
        """
        try:
            mistake = Mistake(
                question=data.question,
                correct_answer=data.correct_answer,
                student_answer=data.student_answer,
                student_id=student_id
            )
            db.add(mistake)
            db.commit()
            db.refresh(mistake)
            logger.info(f"成功创建错题记录，ID: {mistake.id}, 学生ID: {student_id}")
            return mistake
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"创建错题记录失败: {str(e)}")
            raise

    def analyze_mistake(self, db: Session, mistake_id: int) -> dict:
        """
        分析错题
        
        Args:
            db: 数据库会话
            mistake_id: 错题ID
            
        Returns:
            分析结果字典
            
        Raises:
            MistakeNotFoundError: 错题不存在
            LLMServiceError: LLM服务调用失败
        """
        # 获取错题
        mistake = get_mistake_by_id(db, mistake_id)
        if not mistake:
            logger.warning(f"错题 {mistake_id} 不存在")
            raise MistakeNotFoundError(mistake_id)
        
        # 如果已经分析过，可以直接返回（可选）
        if mistake.knowledge_point and mistake.analysis:
            logger.info(f"错题 {mistake_id} 已存在分析结果，返回已有结果")
            return self._format_analysis_result(mistake)
        
        try:
            # 调用LLM进行分析
            logger.info(f"开始分析错题 {mistake_id}")
            result = self.llm.analyze(
                mistake.question,
                mistake.correct_answer,
                mistake.student_answer
            )
            
            # 保存分析结果
            save_analysis(db, mistake_id, result)
            logger.info(f"成功分析错题 {mistake_id}")
            
            # 重新加载错题以获取完整数据
            db.refresh(mistake)
            return self._format_analysis_result(mistake)
            
        except Exception as e:
            logger.error(f"分析错题 {mistake_id} 失败: {str(e)}")
            raise

    def get_mistake(self, db: Session, mistake_id: int) -> Mistake:
        """
        获取错题详情
        
        Args:
            db: 数据库会话
            mistake_id: 错题ID
            
        Returns:
            错题对象
            
        Raises:
            MistakeNotFoundError: 错题不存在
        """
        mistake = get_mistake_by_id(db, mistake_id)
        if not mistake:
            raise MistakeNotFoundError(mistake_id)
        return mistake

    def get_mistake_list(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        knowledge_point: Optional[str] = None,
        error_type: Optional[str] = None,
        has_analysis: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Mistake], int]:
        """
        获取错题列表（支持分页和筛选）
        
        Args:
            db: 数据库会话
            page: 页码（从1开始）
            page_size: 每页数量
            knowledge_point: 知识点筛选（可选）
            error_type: 错误类型筛选（可选）
            has_analysis: 是否已分析（可选，True/False）
            search: 搜索关键词（可选，在题目、答案中搜索）
            
        Returns:
            (错题列表, 总数量) 的元组
        """
        try:
            # 构建查询
            query = db.query(Mistake)
            
            # 知识点筛选
            if knowledge_point:
                query = query.filter(Mistake.knowledge_point == knowledge_point)
            
            # 错误类型筛选
            if error_type:
                query = query.filter(Mistake.error_type == error_type)
            
            # 是否已分析筛选
            if has_analysis is not None:
                if has_analysis:
                    query = query.filter(Mistake.analysis.isnot(None))
                else:
                    query = query.filter(Mistake.analysis.is_(None))
            
            # 搜索关键词
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    or_(
                        Mistake.question.like(search_pattern),
                        Mistake.correct_answer.like(search_pattern),
                        Mistake.student_answer.like(search_pattern)
                    )
                )
            
            # 获取总数
            total = query.count()
            
            # 排序（按创建时间倒序）
            query = query.order_by(Mistake.created_at.desc())
            
            # 分页
            offset = (page - 1) * page_size
            mistakes = query.offset(offset).limit(page_size).all()
            
            logger.info(
                f"获取错题列表 - 页码: {page}, 每页: {page_size}, "
                f"总数: {total}, 返回: {len(mistakes)} 条"
            )
            
            return mistakes, total
            
        except SQLAlchemyError as e:
            logger.error(f"获取错题列表失败: {str(e)}")
            raise

