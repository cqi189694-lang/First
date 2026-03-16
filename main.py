# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api import mistake, analyze, practice, profile, ocr, rag, student, auth, tag
from db.session import engine, Base, SessionLocal
from config import settings
from utils.logger import logger
from utils.auth import hash_password
import models


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("应用启动中...")
    Base.metadata.create_all(bind=engine)
    # seed default admin
    try:
        db = SessionLocal()
        if not db.query(models.models.User).first():
            admin = models.models.User(
                username=settings.DEFAULT_ADMIN_USERNAME,
                email=settings.DEFAULT_ADMIN_EMAIL,
                password_hash=hash_password(settings.DEFAULT_ADMIN_PASSWORD)
            )
            db.add(admin)
            db.commit()
            logger.info("Default admin user created.")
    except Exception as exc:
        logger.error(f"Failed to seed admin user: {str(exc)}")
    finally:
        try:
            db.close()
        except Exception:
            pass
    logger.info("数据库表初始化完成")
    yield
    # 关闭时执行
    logger.info("应用关闭中...")


app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description="大模型赋能错题分析与训练系统",
    lifespan=lifespan
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(mistake.router)
app.include_router(analyze.router)
app.include_router(practice.router)
app.include_router(rag.router)
app.include_router(profile.router)
app.include_router(ocr.router)
app.include_router(student.router)
app.include_router(auth.router)
app.include_router(tag.router)


@app.get("/", tags=["健康检查"])
def health():
    """健康检查接口"""
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "title": settings.APP_TITLE
    }


@app.get("/health", tags=["健康检查"])
def health_check():
    """详细健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "database": "connected",  # 可以添加数据库连接检查
        "llm_service": "configured"  # 可以添加LLM服务检查
    }

