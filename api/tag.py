# api/tag.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db.deps import get_db
from schemas.base import TagCreate, TagUpdate, TagOut, TagItemOut, AddTagToMistake
from services.tag_service import TagService
from utils.logger import logger
from utils.auth import get_current_user

router = APIRouter(prefix="/tags", tags=["标签管理"], dependencies=[Depends(get_current_user)])
service = TagService()


@router.post("", response_model=TagOut, status_code=status.HTTP_201_CREATED)
def create_tag(
    payload: TagCreate,
    db: Session = Depends(get_db)
):
    """创建标签"""
    try:
        return service.create_tag(db, payload.name, payload.color)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"创建标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建标签失败")


@router.get("", response_model=List[TagOut])
def get_tags(
    db: Session = Depends(get_db)
):
    """获取所有标签"""
    try:
        return service.get_tags(db)
    except Exception as e:
        logger.error(f"获取标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取标签失败")


@router.put("/{tag_id}", response_model=TagOut)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    db: Session = Depends(get_db)
):
    """更新标签"""
    try:
        tag = service.update_tag(db, tag_id, payload.name, payload.color)
        if not tag:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")
        return tag
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"更新标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新标签失败")


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db)
):
    """删除标签"""
    try:
        success = service.delete_tag(db, tag_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")
    except Exception as e:
        logger.error(f"删除标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除标签失败")


# ========== 错题标签关联 ==========

@router.post("/mistakes/{mistake_id}", response_model=TagItemOut)
def add_tag_to_mistake(
    mistake_id: int,
    payload: AddTagToMistake,
    db: Session = Depends(get_db)
):
    """给错题添加标签"""
    try:
        service.add_tag_to_mistake(db, mistake_id, payload.tag_id, payload.note)
        # 返回标签信息
        tags = service.get_mistake_tags(db, mistake_id)
        for tag in tags:
            if tag["id"] == payload.tag_id:
                return tag
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"添加标签到错题失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="添加标签失败")


@router.delete("/mistakes/{mistake_id}/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_tag_from_mistake(
    mistake_id: int,
    tag_id: int,
    db: Session = Depends(get_db)
):
    """从错题移除标签"""
    try:
        success = service.remove_tag_from_mistake(db, mistake_id, tag_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签关联不存在")
    except Exception as e:
        logger.error(f"移除标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="移除标签失败")


@router.get("/mistakes/{mistake_id}", response_model=List[TagItemOut])
def get_mistake_tags(
    mistake_id: int,
    db: Session = Depends(get_db)
):
    """获取错题的所有标签"""
    try:
        return service.get_mistake_tags(db, mistake_id)
    except Exception as e:
        logger.error(f"获取错题标签失败: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取错题标签失败")
