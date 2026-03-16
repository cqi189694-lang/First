# services/practice_service.py
from typing import List, Optional, Dict, Tuple
from datetime import datetime, timezone
import math

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models.models import Mistake, Practice, StudentProfile
from ai.llm_client import LLMClient
from config import settings
from utils.logger import logger
from utils.exceptions import MistakeNotFoundError, LLMServiceError
from utils.similarity import find_best_match
from utils.embedding_similarity import find_best_match_with_embeddings


class PracticeService:
    """
    Practice recommendation service.
    """

    def __init__(self):
        self.llm = LLMClient()

    def _get_recent_knowledge_points(self, db: Session) -> List[str]:
        limit = max(1, settings.RECENT_MISTAKE_LIMIT)
        decay_days = max(1, settings.RECENT_MISTAKE_DECAY_DAYS)
        now = datetime.now(timezone.utc)

        recent = (
            db.query(Mistake)
            .filter(Mistake.knowledge_point.isnot(None))
            .order_by(Mistake.created_at.desc())
            .limit(limit)
            .all()
        )

        weights: Dict[str, float] = {}
        for m in recent:
            if not m.knowledge_point:
                continue
            created_at = m.created_at
            if created_at and created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            days_ago = 0.0
            if created_at:
                days_ago = max(0.0, (now - created_at).total_seconds() / 86400.0)
            weight = math.exp(-days_ago / decay_days)
            weights[m.knowledge_point] = weights.get(m.knowledge_point, 0.0) + weight

        return [kp for kp, _ in sorted(weights.items(), key=lambda item: item[1], reverse=True)]

    def _match_profile(
        self,
        knowledge_point: str,
        profiles: List[StudentProfile]
    ) -> Tuple[Optional[StudentProfile], Optional[str], float]:
        if not profiles:
            return None, None, 0.0

        candidate_points = [p.knowledge_point for p in profiles]
        matched_point = None
        similarity_score = 0.0

        if settings.EMBEDDING_MODEL:
            matched_point, similarity_score = find_best_match_with_embeddings(
                knowledge_point,
                candidate_points,
                threshold=settings.EMBEDDING_SIMILARITY_THRESHOLD
            )

        if not matched_point:
            matched_point, similarity_score = find_best_match(
                knowledge_point,
                candidate_points,
                threshold=settings.KNOWLEDGE_POINT_SIMILARITY_THRESHOLD
            )

        if matched_point:
            profile = next(p for p in profiles if p.knowledge_point == matched_point)
            return profile, matched_point, similarity_score

        return None, None, similarity_score

    def _difficulty_from_mastery(self, mastery: float) -> str:
        if mastery < 40:
            return "easy"
        if mastery < 70:
            return "medium"
        return "hard"

    def recommend(
        self,
        db: Session,
        *,
        mistake_id: int,
        student_id: int,
        limit: int = 3
    ) -> List[Practice]:
        mistake = db.get(Mistake, mistake_id)
        if not mistake:
            raise MistakeNotFoundError(mistake_id)

        if not mistake.knowledge_point:
            logger.warning(
                f"Mistake {mistake_id} has no analysis, cannot recommend practices"
            )
            return []

        knowledge_point = mistake.knowledge_point

        try:
            all_profiles = (
                db.query(StudentProfile)
                .filter(StudentProfile.student_id == student_id)
                .all()
            )
        except Exception as exc:
            logger.error(f"Query student profiles failed: {str(exc)}")
            logger.warning(
                "Student profile table may be missing created_at/updated_at."
            )
            all_profiles = []

        profile, matched_kp, similarity_score = self._match_profile(
            knowledge_point,
            all_profiles
        )
        if profile:
            logger.info(
                f"Matched knowledge point: '{knowledge_point}' -> '{matched_kp}' "
                f"(similarity {similarity_score:.2f})"
            )
        else:
            logger.info(
                f"No matching profile for knowledge point '{knowledge_point}' "
                f"(best similarity {similarity_score:.2f})"
            )

        mastery = profile.mastery_score if profile else 50.0
        matched_kp = matched_kp or knowledge_point
        logger.info(
            f"Student {student_id} mastery for '{matched_kp}': {mastery:.1f} "
            f"(source '{knowledge_point}')"
        )

        primary_difficulty = self._difficulty_from_mastery(mastery)

        recent_points = self._get_recent_knowledge_points(db)
        candidate_points = [knowledge_point] + [kp for kp in recent_points if kp != knowledge_point]
        logger.info(
            f"Candidate knowledge points (primary + recent): {candidate_points[:5]}"
        )

        profile_map = {p.knowledge_point: p.mastery_score for p in all_profiles}

        def get_mastery_for_kp(kp: str) -> float:
            if kp in profile_map:
                return profile_map[kp]
            if all_profiles:
                matched_point, _score = find_best_match(
                    kp,
                    list(profile_map.keys()),
                    threshold=settings.KNOWLEDGE_POINT_SIMILARITY_THRESHOLD
                )
                if matched_point and matched_point in profile_map:
                    return profile_map[matched_point]
            return 50.0

        practices: List[Practice] = []
        remaining = limit
        
        # 问题1修复：排除已推荐的题目ID，避免重复
        existing_practice_ids = {p.id for p in practices}
        
        # 问题2修复：同时匹配错题ID对应的学生ID，确保只能推荐该学生的错题
        # 查询该错题对应的学生ID
        mistake_student_id = mistake.student_id
        if mistake_student_id != student_id:
            logger.warning(
                f"Mistake {mistake_id} belongs to student {mistake_student_id}, "
                f"but requested by student {student_id}. Using mistake's student for profile."
            )
            # 重新查询正确学生的画像
            try:
                all_profiles = (
                    db.query(StudentProfile)
                    .filter(StudentProfile.student_id == mistake_student_id)
                    .all()
                )
                profile, matched_kp, similarity_score = self._match_profile(
                    knowledge_point, all_profiles
                )
                mastery = profile.mastery_score if profile else 50.0
                primary_difficulty = self._difficulty_from_mastery(mastery)
            except Exception:
                pass  # 使用默认难度
        
        # 问题3修复：根据掌握度推荐不同难度，但允许一定范围的题目
        # 定义难度优先级：根据掌握度确定主难度，但允许相邻难度
        difficulty_priority = []
        if primary_difficulty == "easy":
            difficulty_priority = ["easy", "medium"]  # 掌握度低：优先简单，允许中等
        elif primary_difficulty == "medium":
            difficulty_priority = ["medium", "easy", "hard"]  # 掌握度中等：优先中等，允许简单和困难
        else:  # hard
            difficulty_priority = ["hard", "medium"]  # 掌握度高：优先困难，允许中等
        
        # 按优先级查找题目
        for difficulty in difficulty_priority:
            if remaining <= 0:
                break
            items = (
                db.query(Practice)
                .filter(
                    Practice.knowledge_point == knowledge_point,
                    Practice.difficulty == difficulty,
                    ~Practice.id.in_(existing_practice_ids) if existing_practice_ids else True  # 排除已推荐的
                )
                .limit(remaining)
                .all()
            )
            if items:
                practices.extend(items)
                remaining = limit - len(practices)
                existing_practice_ids.update({p.id for p in items})
                logger.info(
                    f"Selected {len(items)} practices for knowledge_point='{knowledge_point}', "
                    f"difficulty='{difficulty}', remaining={remaining}"
                )

        if len(practices) < limit:
            need_count = limit - len(practices)
            logger.info(
                "Not enough practices (need {0}, have {1}), generating {2} more".format(
                    limit,
                    len(practices),
                    need_count
                )
            )

            try:
                # 问题3修复：根据剩余数量和难度优先级生成题目
                saved_count = 0
                for difficulty in difficulty_priority:
                    if need_count <= 0:
                        break
                    
                    generated_questions = self.llm.generate_question(
                        reference_question=mistake.question,
                        knowledge_point=knowledge_point,
                        difficulty=difficulty,  # 使用当前优先级的难度
                        count=need_count
                    )

                    for q_data in generated_questions:
                        if need_count <= 0:
                            break
                        try:
                            # 强制使用错题的知识点和当前难度
                            new_practice = Practice(
                                question=q_data["question"],
                                knowledge_point=knowledge_point,
                                difficulty=difficulty  # 使用当前优先级的难度
                            )
                            db.add(new_practice)
                            db.commit()
                            db.refresh(new_practice)
                            practices.append(new_practice)
                            saved_count += 1
                            need_count -= 1
                            logger.info(
                                f"Saved generated practice, id={new_practice.id}, "
                                f"knowledge_point={knowledge_point}, difficulty={difficulty}"
                            )
                        except SQLAlchemyError as exc:
                            db.rollback()
                            logger.error(
                                f"Save generated practice failed: {str(exc)}"
                            )

                logger.info(f"Generated and saved {saved_count} practices")

            except LLMServiceError as exc:
                logger.error(f"AI generate practice failed: {str(exc)}")
                logger.info(f"Return existing {len(practices)} practices")
            except Exception as exc:
                logger.error(f"Unexpected error generating practice: {str(exc)}")

        logger.info(
            f"Recommended {len(practices)} practices for student {student_id} "
            f"(knowledge_point {knowledge_point}, difficulty {primary_difficulty})"
        )
        return practices
