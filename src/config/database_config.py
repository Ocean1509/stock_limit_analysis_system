import os
from typing import Optional, Dict, Any
from .config_manager import get_config


class DatabaseConfig:
    """
    简化版数据库配置类
    直接从配置管理器获取数据库配置
    """
    
    def __init__(self):
        """
        初始化数据库配置，从配置管理器获取
        """
        self.config = get_config()
        
        # 从配置管理器获取数据库配置
        self.host = self.config.db_host
        self.port = self.config.db_port
        self.username = self.config.db_username
        self.password = self.config.db_password
        self.database = self.config.db_name
        self.charset = self.config.db_charset
    
    def get_mysql_url(self) -> str:
        """
        获取MySQL数据库连接URL
        
        Returns:
            str: MySQL数据库连接URL
        """
        return f"mysql+pymysql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}?charset={self.charset}"
    
    def get_mysql_url_no_db(self) -> str:
        """
        获取不包含数据库名的MySQL连接URL（用于创建数据库）
        
        Returns:
            str: 不包含数据库名的MySQL连接URL
        """
        return f"mysql+pymysql://{self.username}:{self.password}@{self.host}:{self.port}"
    
    def get_connection_kwargs(self) -> dict:
        """
        获取连接参数
        
        Returns:
            dict: 连接参数字典
        """
        return {
            "charset": self.charset,
            "connect_timeout": self.config.db_connect_timeout,
            "read_timeout": self.config.db_read_timeout,
            "write_timeout": self.config.db_write_timeout,
        }
    
    def get_engine_kwargs(self) -> dict:
        """
        获取引擎参数
        
        Returns:
            dict: 引擎参数字典
        """
        return {
            "pool_size": self.config.db_pool_size,
            "max_overflow": self.config.db_max_overflow,
            "pool_timeout": self.config.db_pool_timeout,
            "pool_recycle": self.config.db_pool_recycle,
            "pool_pre_ping": self.config.db_pool_pre_ping,
            "echo": self.config.echo_sql,
            "connect_args": self.get_connection_kwargs(),
        }
    
    def validate_config(self) -> bool:
        """
        验证配置的有效性
        
        Returns:
            bool: 配置是否有效
        """
        return self.config.validate_config()
    
    def get_credentials(self):
        """
        获取数据库凭证信息
        
        Returns:
            dict: 包含数据库连接信息的字典
        """
        return {
            'host': self.host,
            'port': self.port,
            'username': self.username,
            'password': self.password,
            'database': self.database,
            'charset': self.charset
        }


def load_database_config() -> DatabaseConfig:
    """
    加载数据库配置
    
    Returns:
        DatabaseConfig: 数据库配置实例
    """
    return DatabaseConfig()


# 全局配置实例
db_config = DatabaseConfig()


if __name__ == "__main__":
    # 打印当前配置
    config = DatabaseConfig()
    
    print("简化版数据库配置:")
    print("=" * 30)
    print(f"主机: {config.host}")
    print(f"端口: {config.port}")
    print(f"用户名: {config.username}")
    print(f"数据库: {config.database}")
    print(f"字符集: {config.charset}")
    
    # 显示URL（隐藏密码）
    mysql_url = config.get_mysql_url()
    import re
    hidden_url = re.sub(r':([^:@]+)@', r':[HIDDEN]@', mysql_url)
    print(f"MySQL URL: {hidden_url}")
    
    # 验证配置
    is_valid = config.validate_config()
    print(f"配置有效性: {'有效' if is_valid else '无效'}")
