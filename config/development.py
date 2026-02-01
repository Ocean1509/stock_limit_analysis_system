"""
开发环境配置
"""
from .settings import Settings
import os


class DevelopmentSettings(Settings):
    """开发环境配置类"""
    debug: bool = True
    log_level: str = "DEBUG"
    
    # 使用开发数据库
    database_url: str = os.getenv("DEV_DATABASE_URL", "sqlite:///./dev_stock_analysis.db")
    
    # 开发环境允许所有来源
    cors_origins: list = ["*"]
    
    # 开发环境特性
    enable_async_tasks: bool = False  # 在开发环境中可能禁用异步任务


class ProductionSettings(Settings):
    """生产环境配置类"""
    debug: bool = False
    log_level: str = "WARNING"
    
    # 生产环境数据库
    database_url: str = os.getenv("PROD_DATABASE_URL", "postgresql://user:password@prod-db:5432/stock_analysis")
    
    # 生产环境安全设置
    cors_origins: list = [
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ]
    
    # 生产环境特性
    enable_async_tasks: bool = True


class TestingSettings(Settings):
    """测试环境配置类"""
    debug: bool = True
    log_level: str = "INFO"
    
    # 使用内存数据库进行测试
    database_url: str = "sqlite:///:memory:"
    
    # 测试环境设置
    cors_origins: list = ["*"]
    enable_async_tasks: bool = False
    test_mode: bool = True


# 根据环境变量选择配置
def get_settings():
    env = os.getenv("ENVIRONMENT", "development")
    if env == "production":
        return ProductionSettings()
    elif env == "testing":
        return TestingSettings()
    else:
        return DevelopmentSettings()