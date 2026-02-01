#!/usr/bin/env python3
"""
MySQL数据库初始化脚本
使用配置管理器从配置文件读取数据库配置
"""

import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# 动态导入模型和配置管理器
def import_modules():
    """动态导入所需模块"""
    try:
        from src.database.models import Base
        from src.config.config_manager import get_config
        return Base, get_config
    except ImportError:
        # 如果绝对导入失败，添加当前目录到路径并尝试导入
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        models_path = os.path.join(parent_dir, 'database')
        config_path = os.path.join(parent_dir, 'config')
        
        # 添加路径到sys.path
        if models_path not in sys.path:
            sys.path.insert(0, models_path)
        if config_path not in sys.path:
            sys.path.insert(0, config_path)
        
        # 现在尝试导入
        import models
        import config_manager
        
        # 重定向Base和get_config
        return models.Base, config_manager.get_config


# 全局变量，稍后初始化
Base = None
get_config = None


def init_mysql_database(db_url: str = None):
    """
    初始化MySQL数据库
    
    Args:
        db_url: MySQL数据库连接URL，如果为None则从配置文件读取
    """
    # 延迟导入
    global Base, get_config
    if Base is None or get_config is None:
        Base, get_config = import_modules()
    
    if db_url is None:
        # 从配置管理器获取数据库URL
        config = get_config()
        db_url = config.get_database_url()
    
    print(f"正在连接到MySQL数据库...")
    # 隐藏密码的部分
    if '@' in db_url:
        at_index = db_url.rfind('@')
        protocol_and_auth = db_url[:at_index]
        host_part = db_url[at_index:]
        
        if '//' in protocol_and_auth:
            auth_part = protocol_and_auth.split('//')[1]
            if ':' in auth_part:
                user_pass = auth_part.split(':')[1]
                protocol_and_user = protocol_and_auth.replace(':' + user_pass, ':***')
                db_url_hidden = protocol_and_user + host_part
            else:
                db_url_hidden = db_url.replace('@', ' [HIDDEN] @')
        else:
            db_url_hidden = db_url.replace('@', ' [HIDDEN] @')
    else:
        db_url_hidden = db_url
    
    print(f"数据库URL: {db_url_hidden}")
    
    try:
        # 从配置中获取数据库名
        config = get_config()
        database_name = config.db_name
        
        # 创建引擎（不包含数据库名，用于创建数据库）
        base_url = f"mysql+pymysql://{config.db_username}:{config.db_password}@{config.db_host}:{config.db_port}"
        temp_engine = create_engine(base_url, echo=False)
        
        # 连接到MySQL服务器并创建数据库（如果不存在）
        with temp_engine.connect() as conn:
            # 检查数据库是否存在
            result = conn.execute(text(f"SHOW DATABASES LIKE '{database_name}'"))
            if result.fetchone():
                print(f"数据库 {database_name} 已存在")
            else:
                # 创建数据库
                conn.execute(text(f"CREATE DATABASE `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                print(f"数据库 {database_name} 创建成功")
                conn.commit()
        
        temp_engine.dispose()
        
        # 创建目标数据库的引擎
        engine = create_engine(db_url, echo=False)
        
        # 创建所有表
        print("正在创建数据表...")
        Base.metadata.create_all(bind=engine)
        print("所有数据表创建成功!")
        
        # 测试连接
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            if result.fetchone()[0] == 1:
                print("数据库连接测试成功!")
            else:
                print("数据库连接测试失败!")
        
        engine.dispose()
        print("\nMySQL数据库初始化完成!")
        
        return True
        
    except SQLAlchemyError as e:
        print(f"MySQL数据库初始化失败: {e}")
        return False
    except Exception as e:
        print(f"发生未知错误: {e}")
        return False


def test_mysql_connection(db_url: str = None):
    """
    测试MySQL连接
    
    Args:
        db_url: MySQL数据库连接URL，如果为None则从配置文件读取
        
    Returns:
        bool: 连接是否成功
    """
    # 延迟导入
    global Base, get_config
    if Base is None or get_config is None:
        Base, get_config = import_modules()
    
    if db_url is None:
        # 从配置管理器获取数据库URL
        config = get_config()
        db_url = config.get_database_url()
    
    try:
        engine = create_engine(db_url, echo=False)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT VERSION()"))
            version = result.fetchone()[0]
            print(f"MySQL版本: {version}")
            return True
    except Exception as e:
        # 如果数据库不存在，尝试连接到MySQL服务器而不指定数据库
        try:
            config = get_config()
            base_url = f"mysql+pymysql://{config.db_username}:{config.db_password}@{config.db_host}:{config.db_port}"
            engine = create_engine(base_url, echo=False)
            with engine.connect() as conn:
                result = conn.execute(text("SELECT VERSION()"))
                version = result.fetchone()[0]
                print(f"MySQL版本: {version}")
                print("MySQL服务器连接正常，数据库尚未创建")
                return True
        except Exception as base_e:
            print(f"MySQL连接测试失败: {base_e}")
            return False


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - MySQL数据库初始化")
    print("=" * 50)
    
    # 延迟导入
    global Base, get_config
    if Base is None or get_config is None:
        Base, get_config = import_modules()
    
    # 从配置管理器获取配置
    config = get_config()
    
    print(f"数据库配置:")
    print(f"  主机: {config.db_host}")
    print(f"  端口: {config.db_port}")
    print(f"  用户: {config.db_username}")
    print(f"  数据库: {config.db_name}")
    print(f"  环境: {config.environment}")
    print()
    
    # 测试连接
    print("正在测试MySQL连接...")
    if test_mysql_connection():
        print("✓ MySQL连接测试成功")
    else:
        print("✗ MySQL连接测试失败")
        print("\n请确认:")
        print("- MySQL服务是否已启动")
        print("- 数据库连接参数是否正确（检查 .env 文件配置）")
        print("- 指定的数据库用户是否有创建数据库的权限")
        return False
    
    # 初始化数据库
    print("\n开始初始化MySQL数据库...")
    success = init_mysql_database()
    
    if success:
        print("\n" + "=" * 50)
        print("MySQL数据库初始化成功!")
        print(f"数据库名称: {config.db_name}")
        print("表结构已创建完成")
        print("使用配置来源: 配置管理器（从环境变量或 .env 文件加载）")
        print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("MySQL数据库初始化失败!")
        print("=" * 50)
    
    return success


if __name__ == "__main__":
    main()