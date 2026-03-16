# api/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.deps import get_db
from models.models import User
from schemas.base import (
    LoginRequest,
    RegisterRequest,
    SendEmailCodeRequest,
    TokenResponse,
    UserOut
)
from config import settings
from utils.auth import verify_password, create_access_token, get_current_user, hash_password
from utils.email_sender import send_email
from utils.otp_store import generate_code, store_code, verify_code, can_send
from utils.logger import logger

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.username == payload.username).first()
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        token = create_access_token(user.username)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "username": user.username,
            "user_type": user.user_type
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Login failed: {str(exc)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/send_email_code")
def send_email_code(payload: SendEmailCodeRequest):
    try:
        email = payload.email
        if not can_send(email):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many attempts, please try later"
            )
        code = generate_code()
        store_code(email, code)
        send_email(
            subject="注册验证码",
            body=f"您的验证码是 {code}，有效期 {settings.EMAIL_OTP_EXPIRE_SECONDS // 60} 分钟。",
            to_email=email
        )
        return {"message": "sent"}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Send email code failed: {str(exc)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Send email failed"
        )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    try:
        password_bytes = payload.password.encode("utf-8")
        print(f"Password length in bytes: {len(password_bytes)}")
        if len(password_bytes) > 72:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"password too long ({len(password_bytes)} bytes, max 72)"
            )
        existing = db.query(User).filter(User.username == payload.username).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already exists"
            )
        existing_email = db.query(User).filter(User.email == payload.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists"
            )
        if not verify_code(payload.email, payload.code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired code"
            )
        try:
            password_hash = hash_password(payload.password)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc)
            )
        user = User(
            username=payload.username,
            email=payload.email,
            password_hash=password_hash
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Register failed: {str(exc)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Register failed"
        )


@router.post("/logout")
def logout():
    return {"message": "ok"}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
