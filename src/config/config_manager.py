#!/usr/bin/env python3
"""
简化版配置管理器
只从 .env 文件读取数据库配置
"""

import os
from pathlib import Path
from dotenv import load_dotenv


class SimpleConfig:
    """
    简化版配置类，只处理数据库配置
    """
    
    def __init__(self, env_file='.env'):
        """
        初始化配置，从 .env 文件加载
        
        Args:
            env_file: .env 文件路径
        """
        # 加载 .env 文件
        env_path = Path(env_file)
        if env_path.exists():
            load_dotenv(env_path)
        
        # 读取数据库配置
        self.db_host = os.getenv('DB_HOST', 'localhost')
        self.db_port = int(os.getenv('DB_PORT', '3306'))
        self.db_username = os.getenv('DB_USERNAME', os.getenv('DB_USER', 'root'))
        self.db_password = os.getenv('DB_PASSWORD', 'password')
        self.db_name = os.getenv('DB_NAME', 'stock_limit_analysis')
        self.db_charset = os.getenv('DB_CHARSET', 'utf8mb4')
        
        # 连接池配置
        self.db_pool_size = int(os.getenv('DB_POOL_SIZE', '10'))
        self.db_max_overflow = int(os.getenv('DB_MAX_OVERFLOW', '20'))
        self.db_pool_timeout = int(os.getenv('DB_POOL_TIMEOUT', '30'))
        self.db_pool_recycle = int(os.getenv('DB_POOL_RECYCLE', '3600'))
        self.db_pool_pre_ping = os.getenv('DB_POOL_PRE_PING', 'True').lower() == 'true'
        
        # 超时配置
        self.db_connect_timeout = int(os.getenv('DB_CONNECT_TIMEOUT', '20'))
        self.db_read_timeout = int(os.getenv('DB_READ_TIMEOUT', '20'))
        self.db_write_timeout = int(os.getenv('DB_WRITE_TIMEOUT', '20'))
        
        # 调试配置
        self.echo_sql = os.getenv('ECHO_SQL', 'False').lower() == 'true'
        
        # 环境配置
        self.environment = os.getenv('ENVIRONMENT', 'development')
    
    def get_database_url(self) -> str:
        """
        获取数据库连接URL
        
        Returns:
            str: 数据库连接URL
        """
        return f"mysql+pymysql://{self.db_username}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?charset={self.db_charset}"
    
    def get_mysql_url(self) -> str:
        """
        获取MySQL连接URL
        
        Returns:
            str: MySQL连接URL
        """
        return self.get_database_url()
    
    def get_connection_kwargs(self) -> dict:
        """
        获取连接参数
        
        Returns:
            dict: 连接参数字典
        """
        return {
            "charset": self.db_charset,
            "connect_timeout": self.db_connect_timeout,
            "read_timeout": self.db_read_timeout,
            "write_timeout": self.db_write_timeout,
        }
    
    def get_engine_kwargs(self) -> dict:
        """
        获取引擎参数
        
        Returns:
            dict: 引擎参数字典
        """
        return {
            "pool_size": self.db_pool_size,
            "max_overflow": self.db_max_overflow,
            "pool_timeout": self.db_pool_timeout,
            "pool_recycle": self.db_pool_recycle,
            "pool_pre_ping": self.db_pool_pre_ping,
            "echo": self.echo_sql,
            "connect_args": self.get_connection_kwargs(),
        }
    
    def validate_config(self) -> bool:
        """
        验证配置的有效性
        
        Returns:
            bool: 配置是否有效
        """
        # 验证必要参数
        if not self.db_host or not self.db_username or not self.db_name:
            return False

        # 验证端口范围
        if not (1 <= self.db_port <= 65535):
            return False

        # 验证连接池参数
        if self.db_pool_size <= 0 or self.db_max_overflow < 0:
            return False

        return True


# 全局配置实例
simple_config = SimpleConfig()


def get_config():
    """
    获取配置实例
    
    Returns:
        SimpleConfig: 配置实例
    """
    return simple_config


if __name__ == "__main__":
    # 测试配置加载
    config = SimpleConfig()
    
    print("简化版配置管理器测试:")
    print("=" * 40)
    print(f"数据库主机: {config.db_host}")
    print(f"数据库端口: {config.db_port}")
    print(f"数据库用户: {config.db_username}")
    print(f"数据库名: {config.db_name}")
    print(f"连接池大小: {config.db_pool_size}")
    print(f"最大溢出: {config.db_max_overflow}")
    print(f"环境: {config.environment}")
    
    # 显示数据库URL（隐藏密码）
    db_url = config.get_database_url()
    if '@' in config.db_password:
        hidden_url = db_url.replace(config.db_password, '[HIDDEN]')
    else:
        # 更安全的密码隐藏
        import re
        hidden_url = re.sub(r':([^:@]+)@', r':[HIDDEN]@', db_url)
    print(f"数据库URL: {hidden_url}")
    
    print(f"配置有效性: {'有效' if config.validate_config() else '无效'}")
