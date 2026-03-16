# services/profile_service.py
import json
import math
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models.models import StudentProfile, Student
from config import settings
from utils.logger import logger
from utils.similarity import find_best_match


class ProfileService:
    """Student profile service with intelligent mastery scoring."""

    def _calculate_mastery_delta(
        self,
        current_mastery: float,
        is_correct: bool,
        difficulty: str = "medium",
        practice_count: int = 0,
        streak: int = 0
    ) -> float:
        """
        智能计算掌握度变化值
        
        考虑因素：
        1. 基础分值（根据难度调整）
        2. 连续正确/错误奖励/惩罚
        3. 练习次数衰减（避免刷分）
        4. 当前掌握度位置（高分难升，低分易升）
        """
        # 基础分值（根据难度）
        difficulty_weights = {"easy": 0.8, "medium": 1.0, "hard": 1.2}
        weight = difficulty_weights.get(difficulty, 1.0)
        
        base_delta = 12 if is_correct else -10
        delta = base_delta * weight
        
        # 连续正确/错误加成
        if is_correct and streak > 0:
            # 连续正确有加成，但递减（防止暴涨）
            streak_bonus = min(streak * 1.5, 5)
            delta += streak_bonus
        elif not is_correct and streak < 0:
            # 连续错误惩罚加重
            streak_penalty = min(abs(streak) * 1.2, 4)
            delta -= streak_penalty
        
        # 练习次数衰减（练习越多，单次变化越小，趋于稳定）
        if practice_count > 10:
            decay = min((practice_count - 10) * 0.02, 0.3)
            delta *= (1 - decay)
        
        # 当前掌握度位置调整（高分难升，低分易升）
        if is_correct:
            # 掌握度越高，提升越难
            if current_mastery > 80:
                delta *= 0.7
            elif current_mastery > 60:
                delta *= 0.85
        else:
            # 掌握度越低，扣分越狠
            if current_mastery < 30:
                delta *= 1.3
            elif current_mastery < 50:
                delta *= 1.1
        
        return round(delta, 2)

    def _calculate_time_decay_factor(self, last_practice_at: Optional[datetime]) -> float:
        """
        计算时间衰减因子
        长时间不练习，掌握度会"遗忘"
        """
        if not last_practice_at:
            return 1.0
        
        now = datetime.now(timezone.utc)
        if last_practice_at.tzinfo is None:
            last_practice_at = last_practice_at.replace(tzinfo=timezone.utc)
        
        days_since = (now - last_practice_at).total_seconds() / 86400
        
        # 7天内无衰减，超过7天开始衰减
        if days_since <= 7:
            return 1.0
        elif days_since <= 30:
            # 7-30天，轻微衰减
            return 1.0 - (days_since - 7) * 0.005
        else:
            # 超过30天，最大衰减20%
            return 0.8

    def _update_mastery_history(
        self,
        profile: StudentProfile,
        new_score: float
    ) -> None:
        """更新掌握度历史记录"""
        try:
            history = []
            if profile.mastery_history:
                history = json.loads(profile.mastery_history)
            
            # 只保留最近30条记录
            history.append({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "score": new_score,
                "practice_count": profile.practice_count
            })
            history = history[-30:]
            
            profile.mastery_history = json.dumps(history)
        except Exception as e:
            logger.warning(f"Failed to update mastery history: {e}")

    def _update_error_patterns(
        self,
        profile: StudentProfile,
        error_type: Optional[str],
        is_correct: bool
    ) -> None:
        """更新错误模式统计"""
        if is_correct or not error_type:
            return
        
        try:
            patterns = {}
            if profile.error_patterns:
                patterns = json.loads(profile.error_patterns)
            
            patterns[error_type] = patterns.get(error_type, 0) + 1
            profile.error_patterns = json.dumps(patterns)
        except Exception as e:
            logger.warning(f"Failed to update error patterns: {e}")

    def update_mastery(
        self,
        db: Session,
        *,
        student_id: int,
        knowledge_point: str,
        is_correct: bool,
        difficulty: str = "medium",
        error_type: Optional[str] = None
    ) -> StudentProfile:
        """
        智能更新学生知识点掌握度
        
        Args:
            db: 数据库会话
            student_id: 学生ID
            knowledge_point: 知识点
            is_correct: 是否答对
            difficulty: 题目难度 (easy/medium/hard)
            error_type: 错误类型（答错时记录）
        """
        try:
            # 查找或创建画像
            all_profiles = (
                db.query(StudentProfile)
                .filter(StudentProfile.student_id == student_id)
                .all()
            )

            profile = None
            matched_point = None
            if all_profiles:
                candidate_points = [p.knowledge_point for p in all_profiles]
                matched_point, similarity_score = find_best_match(
                    knowledge_point,
                    candidate_points,
                    threshold=settings.KNOWLEDGE_POINT_SIMILARITY_THRESHOLD
                )

                if matched_point:
                    profile = next(p for p in all_profiles if p.knowledge_point == matched_point)
                    logger.info(
                        f"Matched knowledge point: '{knowledge_point}' -> '{matched_point}'"
                    )
                    knowledge_point = matched_point

            if not profile:
                profile = StudentProfile(
                    student_id=student_id,
                    knowledge_point=knowledge_point,
                    mastery_score=50.0,
                    practice_count=0,
                    correct_count=0,
                    wrong_count=0,
                    streak_count=0
                )
                db.add(profile)
                logger.info(
                    f"Initialized profile for user {student_id}, knowledge_point '{knowledge_point}'"
                )

            # 应用时间衰减
            time_decay = self._calculate_time_decay_factor(profile.last_practice_at)
            
            # 更新连续记录
            if is_correct:
                if profile.streak_count >= 0:
                    profile.streak_count += 1
                else:
                    profile.streak_count = 1
                profile.correct_count += 1
            else:
                if profile.streak_count <= 0:
                    profile.streak_count -= 1
                else:
                    profile.streak_count = -1
                profile.wrong_count += 1
            
            profile.practice_count += 1
            profile.last_practice_at = datetime.now(timezone.utc)

            # 计算新的掌握度
            old_score = profile.mastery_score * time_decay  # 应用时间衰减
            delta = self._calculate_mastery_delta(
                current_mastery=old_score,
                is_correct=is_correct,
                difficulty=difficulty,
                practice_count=profile.practice_count,
                streak=profile.streak_count
            )
            
            new_score = max(0.0, min(100.0, old_score + delta))
            profile.mastery_score = round(new_score, 2)

            # 更新历史记录和错误模式
            self._update_mastery_history(profile, profile.mastery_score)
            self._update_error_patterns(profile, error_type, is_correct)

            db.commit()
            db.refresh(profile)
            logger.info(
                f"User {student_id} '{knowledge_point}': {old_score:.1f} -> {profile.mastery_score:.1f} "
                f"(correct={is_correct}, streak={profile.streak_count}, decay={time_decay:.2f})"
            )
            return profile
            
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Update mastery failed: {str(e)}")
            raise

    def get_profiles(
        self,
        db: Session,
        *,
        student_id: int,
        knowledge_point: Optional[str] = None
    ) -> List[dict]:
        """
        获取学生画像列表（包含完整统计信息）
        """
        query = db.query(StudentProfile).filter(
            StudentProfile.student_id == student_id
        )

        if knowledge_point:
            all_profiles = query.all()
            if all_profiles:
                candidate_points = [p.knowledge_point for p in all_profiles]
                matched_point, similarity_score = find_best_match(
                    knowledge_point,
                    candidate_points,
                    threshold=settings.KNOWLEDGE_POINT_SIMILARITY_THRESHOLD
                )

                if matched_point:
                    query = query.filter(StudentProfile.knowledge_point == matched_point)
                    logger.info(
                        f"Filter knowledge point: '{knowledge_point}' -> '{matched_point}'"
                    )
                else:
                    return []
            else:
                return []

        profiles = query.order_by(StudentProfile.mastery_score.asc()).all()
        student = db.query(Student).filter(Student.id == student_id).first()
        student_name = student.name if student else None
        
        logger.info(f"Fetched {len(profiles)} profiles for student {student_id}")
        return [self._format_profile(p, student_name) for p in profiles]

    def _format_profile(self, profile: StudentProfile, student_name: Optional[str]) -> dict:
        """格式化画像数据"""
        # 计算正确率
        accuracy = 0.0
        if profile.practice_count > 0:
            accuracy = round(profile.correct_count / profile.practice_count * 100, 1)
        
        # 解析错误模式
        error_patterns = {}
        if profile.error_patterns:
            try:
                error_patterns = json.loads(profile.error_patterns)
            except:
                pass
        
        # 解析掌握度历史
        mastery_history = []
        if profile.mastery_history:
            try:
                mastery_history = json.loads(profile.mastery_history)
            except:
                pass
        
        # 计算趋势
        trend = self._calculate_trend(mastery_history)
        
        return {
            "id": profile.id,
            "student_id": profile.student_id,
            "student_name": student_name,
            "knowledge_point": profile.knowledge_point,
            "mastery_score": profile.mastery_score,
            "practice_count": profile.practice_count,
            "correct_count": profile.correct_count,
            "wrong_count": profile.wrong_count,
            "accuracy": accuracy,
            "streak_count": profile.streak_count,
            "last_practice_at": profile.last_practice_at,
            "error_patterns": error_patterns,
            "mastery_history": mastery_history,
            "trend": trend,
            "created_at": profile.created_at,
            "updated_at": profile.updated_at,
        }

    def _calculate_trend(self, history: List[dict]) -> str:
        """计算学习趋势"""
        if len(history) < 3:
            return "stable"
        
        # 取最近5次记录
        recent = history[-5:]
        scores = [h["score"] for h in recent]
        
        if len(scores) < 2:
            return "stable"
        
        # 简单线性回归判断趋势
        n = len(scores)
        x_mean = (n - 1) / 2
        y_mean = sum(scores) / n
        
        numerator = sum((i - x_mean) * (scores[i] - y_mean) for i in range(n))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return "stable"
        
        slope = numerator / denominator
        
        if slope > 2:
            return "improving_fast"
        elif slope > 0.5:
            return "improving"
        elif slope < -2:
            return "declining_fast"
        elif slope < -0.5:
            return "declining"
        else:
            return "stable"

    def get_learning_curve(
        self,
        db: Session,
        student_id: int,
        knowledge_point: str
    ) -> Optional[dict]:
        """
        获取学习曲线数据
        
        Returns:
            包含时间序列数据的学习曲线
        """
        profile = (
            db.query(StudentProfile)
            .filter(
                StudentProfile.student_id == student_id,
                StudentProfile.knowledge_point == knowledge_point
            )
            .first()
        )
        
        if not profile or not profile.mastery_history:
            return None
        
        try:
            history = json.loads(profile.mastery_history)
        except:
            return None
        
        return {
            "student_id": student_id,
            "knowledge_point": knowledge_point,
            "current_mastery": profile.mastery_score,
            "practice_count": profile.practice_count,
            "accuracy": round(profile.correct_count / profile.practice_count * 100, 1) if profile.practice_count > 0 else 0,
            "curve_data": history,
            "trend": self._calculate_trend(history)
        }

    def get_weak_points(
        self,
        db: Session,
        student_id: int,
        limit: int = 5
    ) -> List[dict]:
        """
        获取学生的薄弱知识点（掌握度低于60且练习过）
        """
        profiles = (
            db.query(StudentProfile)
            .filter(
                StudentProfile.student_id == student_id,
                StudentProfile.mastery_score < 60,
                StudentProfile.practice_count > 0
            )
            .order_by(StudentProfile.mastery_score.asc())
            .limit(limit)
            .all()
        )
        
        return [
            {
                "knowledge_point": p.knowledge_point,
                "mastery_score": p.mastery_score,
                "practice_count": p.practice_count,
                "accuracy": round(p.correct_count / p.practice_count * 100, 1) if p.practice_count > 0 else 0,
                "last_practice_at": p.last_practice_at
            }
            for p in profiles
        ]

    def get_overall_stats(self, db: Session, student_id: int) -> dict:
        """
        获取学生整体学习统计
        """
        profiles = (
            db.query(StudentProfile)
            .filter(StudentProfile.student_id == student_id)
            .all()
        )
        
        if not profiles:
            return {
                "student_id": student_id,
                "total_knowledge_points": 0,
                "average_mastery": 0,
                "total_practices": 0,
                "overall_accuracy": 0,
                "mastered_count": 0,  # 掌握度>=80
                "learning_count": 0,  # 掌握度60-80
                "weak_count": 0       # 掌握度<60
            }
        
        total_practices = sum(p.practice_count for p in profiles)
        total_correct = sum(p.correct_count for p in profiles)
        
        mastered = sum(1 for p in profiles if p.mastery_score >= 80)
        learning = sum(1 for p in profiles if 60 <= p.mastery_score < 80)
        weak = sum(1 for p in profiles if p.mastery_score < 60)
        
        return {
            "student_id": student_id,
            "total_knowledge_points": len(profiles),
            "average_mastery": round(sum(p.mastery_score for p in profiles) / len(profiles), 1),
            "total_practices": total_practices,
            "overall_accuracy": round(total_correct / total_practices * 100, 1) if total_practices > 0 else 0,
            "mastered_count": mastered,
            "learning_count": learning,
            "weak_count": weak
        }
