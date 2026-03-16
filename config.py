# config.py
from typing import Optional

try:
    # Pydantic v2
    from pydantic_settings import BaseSettings
except ImportError:
    # Pydantic v1
    from pydantic import BaseSettings


class Settings(BaseSettings):
    # 数据库配置
    DATABASE_URL: str = "mysql+pymysql://root:245625@localhost:3306/test"
    
    # LLM配置
    LLM_MODEL: str = "deepseek-chat"
    LLM_BASE_URL: str = "https://api.deepseek.com/v1"
    LLM_API_KEY: str = "sk-5f16a9982aa2407f8ee73ea68aee582e"
    LLM_TEMPERATURE: float = 0.2
    LLM_TIMEOUT: int = 60  # 超时时间（秒）
    LLM_MAX_RETRIES: int = 3  # 最大重试次数
    
    # RAG配置
    ENABLE_RAG: bool = False  # 是否启用RAG功能
    EMBEDDING_MODEL: Optional[str] = "embed_qwen3:latest"
    EMBEDDING_PROVIDER: str = "ollama"
    EMBEDDING_BASE_URL: str = "http://localhost:11434"
    EMBEDDING_SIMILARITY_THRESHOLD: float = 0.75
    VECTOR_DB_PATH: Optional[str] = None

    # Recommendation tuning
    RECENT_MISTAKE_LIMIT: int = 20
    RECENT_MISTAKE_DECAY_DAYS: int = 14

    # Auth settings
    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 720
    DEFAULT_ADMIN_USERNAME: str = "admin"
    DEFAULT_ADMIN_PASSWORD: str = "admin123"
    DEFAULT_ADMIN_EMAIL: str = "admin@example.com"

    # Email OTP settings
    SMTP_HOST: str = "smtp.qq.com"
    SMTP_PORT: int = 465
    SMTP_USER: str = "3497515143@qq.com"
    SMTP_PASSWORD: str = "uszxqdneoljydaca"
    SMTP_USE_SSL: bool = True
    EMAIL_OTP_EXPIRE_SECONDS: int = 120
    EMAIL_OTP_MAX_ATTEMPTS: int = 5

    # Redis settings
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    OCR_LANG: str = "ch"
    OCR_USE_GPU: bool = False
    OCR_USE_ANGLE_CLS: bool = True
    
    # 应用配置
    APP_TITLE: str = "LLM Mistake Analysis System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    
    # 知识点相似度配置
    KNOWLEDGE_POINT_SIMILARITY_THRESHOLD: float = 0.7  # 知识点相似度阈值（0.0-1.0）
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()

