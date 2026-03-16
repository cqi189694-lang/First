# api/student.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from db.deps import get_db
from schemas.base import StudentCreate, StudentOut, StudentUpdate
from services.student_service import StudentService
from utils.logger import logger
from utils.auth import get_current_user

router = APIRouter(prefix="/students", tags=["students"], dependencies=[Depends(get_current_user)])
service = StudentService()


@router.get("/by-user/{user_id}", response_model=List[StudentOut])
def get_students_by_user(user_id: int, db: Session = Depends(get_db)):
    """获取某个账号下的所有学生"""
    try:
        students = service.get_students_by_user(db, user_id=user_id)
        return [
            {
                "student_id": s.id,
                "user_id": s.user_id,
                "name": s.name,
                "student_no": s.student_no,
                "grade": s.grade,
                "class_name": s.class_name,
                "created_at": s.created_at,
                "updated_at": s.updated_at,
            }
            for s in students
        ]
    except Exception as e:
        logger.error(f"Get students by user failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Get students failed"
        )


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    try:
        student = service.get_student(db, student_id=student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        return {
            "student_id": student.id,
            "user_id": student.user_id,
            "name": student.name,
            "student_no": student.student_no,
            "grade": student.grade,
            "class_name": student.class_name,
            "created_at": student.created_at,
            "updated_at": student.updated_at,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get student failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Get student failed"
        )


@router.post("", response_model=StudentOut)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    """创建学生"""
    try:
        student = service.create_student(
            db,
            user_id=payload.user_id,
            name=payload.name,
            student_no=payload.student_no,
            grade=payload.grade,
            class_name=payload.class_name
        )
        return {
            "student_id": student.id,
            "user_id": student.user_id,
            "name": student.name,
            "student_no": student.student_no,
            "grade": student.grade,
            "class_name": student.class_name,
            "created_at": student.created_at,
            "updated_at": student.updated_at,
        }
    except Exception as e:
        logger.error(f"Create student failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Create student failed"
        )


@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)):
    """更新学生信息"""
    try:
        student = service.update_student(
            db,
            student_id=student_id,
            name=payload.name,
            student_no=payload.student_no,
            grade=payload.grade,
            class_name=payload.class_name
        )
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        return {
            "student_id": student.id,
            "user_id": student.user_id,
            "name": student.name,
            "student_no": student.student_no,
            "grade": student.grade,
            "class_name": student.class_name,
            "created_at": student.created_at,
            "updated_at": student.updated_at,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update student failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Update student failed"
        )

