import json
from sqlalchemy.orm import Session
from models.models import Mistake

def get_mistake_by_id(db: Session, mistake_id: int) -> Mistake:
    return db.query(Mistake).filter(Mistake.id == mistake_id).first()

def create_mistake(db: Session, data, student_id: int = None) -> Mistake:
    mistake = Mistake(
        question=data.question,
        correct_answer=data.correct_answer,
        student_answer=data.student_answer,
        student_id=student_id
    )
    db.add(mistake)
    db.commit()
    db.refresh(mistake)
    return mistake

def save_analysis(db: Session, mistake_id: int, result: dict) -> Mistake:
    """保存AI分析结果到数据库，包括完整的结构化数据"""
    mistake = get_mistake_by_id(db, mistake_id)
    if not mistake:
        raise ValueError("Mistake not found")

    # 基础分析结果
    mistake.knowledge_point = result.get("knowledge_point")
    mistake.error_type = result.get("error_type")
    mistake.analysis = result.get("analysis")
    mistake.confidence = result.get("confidence")
    
    # 保存完整的analysis_detail JSON
    analysis_detail = result.get("analysis_detail")
    if analysis_detail is not None:
        mistake.analysis_detail = json.dumps(analysis_detail, ensure_ascii=False)
        
        # 解析并保存主要原因（便于查询和统计）
        main_cause = analysis_detail.get("main_cause", {}) if isinstance(analysis_detail, dict) else {}
        if main_cause:
            mistake.main_cause_tag = main_cause.get("tag")
            mistake.main_cause_detail = main_cause.get("detail")
            mistake.main_cause_confidence = main_cause.get("confidence")
        
        # 保存分层诊断（便于按层查询）
        layers = analysis_detail.get("layers", {}) if isinstance(analysis_detail, dict) else {}
        if layers:
            if layers.get("concept"):
                mistake.layer_concept = json.dumps(layers["concept"], ensure_ascii=False)
            if layers.get("method"):
                mistake.layer_method = json.dumps(layers["method"], ensure_ascii=False)
            if layers.get("step"):
                mistake.layer_step = json.dumps(layers["step"], ensure_ascii=False)
            if layers.get("bias"):
                mistake.layer_bias = json.dumps(layers["bias"], ensure_ascii=False)
        
        # 保存干预建议
        interventions = analysis_detail.get("interventions", []) if isinstance(analysis_detail, dict) else []
        if interventions:
            mistake.interventions = json.dumps(interventions, ensure_ascii=False)
        
        # 保存趋势追踪
        trace = analysis_detail.get("trace", {}) if isinstance(analysis_detail, dict) else {}
        if trace:
            mistake.trace_trend = trace.get("trend")
            mistake.trace_note = trace.get("note")

    db.commit()
    db.refresh(mistake)
    return mistake
