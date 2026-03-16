# services/student_service.py
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from typing import Optional, List

from models.models import Student, User
from utils.logger import logger


class StudentService:
    """学生服务 - 管理学生信息"""
    
    def get_student(self, db: Session, student_id: int) -> Optional[Student]:
        """获取学生信息"""
        return db.query(Student).filter(Student.id == student_id).first()
    
    def get_students_by_user(self, db: Session, user_id: int) -> List[Student]:
        """获取某个账号下的所有学生"""
        return db.query(Student).filter(Student.user_id == user_id).all()

    def create_student(self, db: Session, user_id: int, name: str, 
                       student_no: str = None, grade: str = None, 
                       class_name: str = None) -> Student:
        """创建学生信息"""
        try:
            student = Student(
                user_id=user_id,
                name=name,
                student_no=student_no,
                grade=grade,
                class_name=class_name
            )
            db.add(student)
            db.commit()
            db.refresh(student)
            logger.info(f"Created student '{name}' for user {user_id}")
            return student
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Create student failed: {str(e)}")
            raise
    
    def update_student(self, db: Session, student_id: int, 
                       name: str = None, student_no: str = None,
                       grade: str = None, class_name: str = None) -> Optional[Student]:
        """更新学生信息"""
        try:
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                return None
            
            if name is not None:
                student.name = name
            if student_no is not None:
                student.student_no = student_no
            if grade is not None:
                student.grade = grade
            if class_name is not None:
                student.class_name = class_name
            
            db.commit()
            db.refresh(student)
            logger.info(f"Updated student {student_id}")
            return student
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Update student failed: {str(e)}")
            raise
