#!/usr/bin/env python3
"""
数据库连接和操作工具类
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from contextlib import contextmanager
import os
from typing import Optional, Generator, Any
from .models import Base
from .fund_flow_models import Base as FundFlowBase
from ..config.database_config import DatabaseConfig


class DatabaseManager:
    """
    数据库管理器
    """
    
    def __init__(self, db_url: Optional[str] = None):
        """
        初始化数据库管理器
        
        Args:
            db_url: 数据库连接URL，默认从配置文件读取
        """
        if db_url is None:
            # 使用配置类获取数据库URL
            self.config = DatabaseConfig()
            db_url = self.config.get_mysql_url()
        else:
            self.config = None  # 如果传入了URL，则不使用默认配置
        
        # 确保URL使用MySQL驱动
        if not db_url.startswith('mysql'):
            raise ValueError('数据库URL必须使用MySQL协议 (mysql+pymysql://)')
        
        self.db_url = db_url
        
        # 获取引擎参数（从配置中获取）
        engine_kwargs = {}
        if hasattr(self, 'config') and self.config:
            engine_kwargs.update(self.config.get_engine_kwargs())
        
        self.engine = create_engine(self.db_url, **engine_kwargs)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def init_database(self):
        """
        初始化数据库，创建所有表
        """
        try:
            Base.metadata.create_all(bind=self.engine)
            FundFlowBase.metadata.create_all(bind=self.engine)
            print("数据库表创建成功")
        except SQLAlchemyError as e:
            print(f"数据库初始化失败: {e}")
            raise
    
    @contextmanager
    def get_session(self) -> Generator[Any, None, None]:
        """
        获取数据库会话的上下文管理器
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def test_connection(self) -> bool:
        """
        测试数据库连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            with self.get_session() as session:
                result = session.execute(text("SELECT 1"))
                return result.fetchone()[0] == 1
        except Exception as e:
            print(f"数据库连接测试失败: {e}")
            return False
    
    def execute_sql(self, sql: str, params: Optional[dict] = None) -> Any:
        """
        执行原生SQL语句
        
        Args:
            sql: SQL语句
            params: 参数字典
            
        Returns:
            执行结果
        """
        with self.get_session() as session:
            result = session.execute(text(sql), params or {})
            session.commit()
            return result
    
    def bulk_insert(self, model_class, data_list: list):
        """
        批量插入数据
        
        Args:
            model_class: SQLAlchemy模型类
            data_list: 要插入的数据列表
        """
        with self.get_session() as session:
            session.bulk_insert_mappings(model_class, data_list)
            session.commit()


# 创建全局数据库管理器实例
db_manager = DatabaseManager()


def get_db():
    """
    FastAPI依赖项，获取数据库会话
    """
    manager = DatabaseManager()
    db = manager.SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    # 测试数据库连接
    db_manager = DatabaseManager()
    
    print("正在测试数据库连接...")
    if db_manager.test_connection():
        print("数据库连接成功!")
        
        print("正在初始化数据库...")
        db_manager.init_database()
        print("数据库初始化完成!")
    else:
        print("数据库连接失败，请检查连接配置")