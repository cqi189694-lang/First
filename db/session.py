# db/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # 仅在DEBUG模式下显示SQL
    pool_pre_ping=True,
    pool_recycle=3600,  # 连接池回收时间（秒）
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

class Base(DeclarativeBase):
    pass
