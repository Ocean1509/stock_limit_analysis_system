"""
应用设置配置
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""
    # 数据库配置
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./stock_analysis.db")
    
    # Redis配置
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # API配置
    api_v1_prefix: str = "/api/v1"
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    project_name: str = "股票涨停跌停分析系统"
    version: str = "0.1.0"
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # 数据源配置
    tushare_token: Optional[str] = os.getenv("TUSHARE_TOKEN")
    akshare_token: Optional[str] = os.getenv("AKSHARE_TOKEN")
    
    # Celery配置
    celery_broker_url: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    celery_result_backend: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    
    # 其他配置
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    timezone: str = os.getenv("TZ", "Asia/Shanghai")


# 创建全局配置实例
settings = Settings()