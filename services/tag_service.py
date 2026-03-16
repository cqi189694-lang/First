# services/tag_service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models.models import MistakeTag, MistakeTagItem, Mistake
from utils.logger import logger


class TagService:
    """错题标签服务"""

    def create_tag(self, db: Session, name: str, color: str = "#409eff") -> MistakeTag:
        """创建标签"""
        try:
            # 检查是否已存在
            existing = db.query(MistakeTag).filter(
                MistakeTag.name == name
            ).first()
            if existing:
                raise ValueError(f"标签 '{name}' 已存在")
            
            tag = MistakeTag(
                name=name,
                color=color
            )
            db.add(tag)
            db.commit()
            db.refresh(tag)
            logger.info(f"创建标签: {name}")
            return tag
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"创建标签失败: {str(e)}")
            raise

    def get_tags(self, db: Session) -> List[MistakeTag]:
        """获取所有标签"""
        return db.query(MistakeTag).all()

    def update_tag(self, db: Session, tag_id: int, 
                   name: Optional[str] = None, color: Optional[str] = None) -> Optional[MistakeTag]:
        """更新标签"""
        try:
            tag = db.query(MistakeTag).filter(
                MistakeTag.id == tag_id
            ).first()
            if not tag:
                return None
            
            if name:
                # 检查新名称是否冲突
                existing = db.query(MistakeTag).filter(
                    MistakeTag.name == name,
                    MistakeTag.id != tag_id
                ).first()
                if existing:
                    raise ValueError(f"标签 '{name}' 已存在")
                tag.name = name
            if color:
                tag.color = color
            
            db.commit()
            db.refresh(tag)
            logger.info(f"更新标签: {tag_id}")
            return tag
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"更新标签失败: {str(e)}")
            raise

    def delete_tag(self, db: Session, tag_id: int) -> bool:
        """删除标签"""
        try:
            tag = db.query(MistakeTag).filter(
                MistakeTag.id == tag_id
            ).first()
            if not tag:
                return False
            
            # 先删除关联
            db.query(MistakeTagItem).filter(
                MistakeTagItem.tag_id == tag_id
            ).delete()
            
            db.delete(tag)
            db.commit()
            logger.info(f"删除标签: {tag_id}")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"删除标签失败: {str(e)}")
            raise

    def add_tag_to_mistake(self, db: Session, mistake_id: int, tag_id: int, 
                          note: str = "") -> MistakeTagItem:
        """给错题添加标签"""
        try:
            # 验证标签存在
            tag = db.query(MistakeTag).filter(
                MistakeTag.id == tag_id
            ).first()
            if not tag:
                raise ValueError("标签不存在")
            
            # 验证错题存在
            mistake = db.query(Mistake).filter(Mistake.id == mistake_id).first()
            if not mistake:
                raise ValueError("错题不存在")
            
            # 检查是否已关联
            existing = db.query(MistakeTagItem).filter(
                MistakeTagItem.mistake_id == mistake_id,
                MistakeTagItem.tag_id == tag_id
            ).first()
            if existing:
                raise ValueError("该标签已添加到此错题")
            
            item = MistakeTagItem(
                mistake_id=mistake_id,
                tag_id=tag_id,
                note=note
            )
            db.add(item)
            db.commit()
            db.refresh(item)
            logger.info(f"给错题 {mistake_id} 添加标签 {tag_id}")
            return item
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"添加标签到错题失败: {str(e)}")
            raise

    def remove_tag_from_mistake(self, db: Session, mistake_id: int, tag_id: int) -> bool:
        """从错题移除标签"""
        try:
            item = db.query(MistakeTagItem).filter(
                MistakeTagItem.mistake_id == mistake_id,
                MistakeTagItem.tag_id == tag_id
            ).first()
            if not item:
                return False
            
            db.delete(item)
            db.commit()
            logger.info(f"从错题 {mistake_id} 移除标签 {tag_id}")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"移除标签失败: {str(e)}")
            raise

    def get_mistake_tags(self, db: Session, mistake_id: int) -> List[dict]:
        """获取错题的所有标签"""
        items = db.query(MistakeTagItem, MistakeTag).join(
            MistakeTag, MistakeTagItem.tag_id == MistakeTag.id
        ).filter(
            MistakeTagItem.mistake_id == mistake_id
        ).all()
        
        return [
            {
                "id": tag.id,
                "name": tag.name,
                "color": tag.color,
                "note": item.note,
                "review_count": item.review_count,
                "last_reviewed_at": item.last_reviewed_at
            }
            for item, tag in items
        ]

    def get_mistakes_by_tag(self, db: Session, tag_id: int, student_id: int) -> List[int]:
        """获取标签下的所有错题ID（限定学生）"""
        items = db.query(MistakeTagItem).join(
            Mistake, MistakeTagItem.mistake_id == Mistake.id
        ).filter(
            MistakeTagItem.tag_id == tag_id,
            Mistake.student_id == student_id
        ).all()
        return [item.mistake_id for item in items]
