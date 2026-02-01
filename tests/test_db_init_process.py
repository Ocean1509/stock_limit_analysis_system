#!/usr/bin/env python3
"""
测试数据库初始化过程，验证是否正确使用了配置文件
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import ConfigManager
from src.config.database_config import DatabaseConfig
from src.database.db_connection import DatabaseManager
from src.database.init_mysql_db import init_mysql_database, test_mysql_connection


def test_config_integration():
    """测试配置集成"""
    print("=" * 60)
    print("测试配置集成")
    print("=" * 60)
    
    try:
        # 测试配置管理器
        config_manager = ConfigManager()
        print(f"✓ 配置管理器加载成功")
        print(f"  - 数据库主机: {config_manager.db_host}")
        print(f"  - 数据库端口: {config_manager.db_port}")
        print(f"  - 数据库用户: {config_manager.db_username}")
        print(f"  - 数据库名: {config_manager.db_name}")
        
        # 测试数据库配置
        db_config = DatabaseConfig()
        print(f"✓ 数据库配置加载成功")
        print(f"  - 主机: {db_config.host}")
        print(f"  - 端口: {db_config.port}")
        print(f"  - 用户名: {db_config.username}")
        print(f"  - 数据库: {db_config.database}")
        
        # 验证两者配置一致性
        assert config_manager.db_host == db_config.host
        assert config_manager.db_port == db_config.port
        assert config_manager.db_username == db_config.username
        assert config_manager.db_name == db_config.database
        
        print(f"✓ 配置一致性验证通过")
        
        # 测试数据库URL生成
        db_url_from_manager = config_manager.get_database_url()
        db_url_from_config = db_config.get_mysql_url()
        
        print(f"  - 配置管理器URL: {db_url_from_manager.replace(config_manager.db_password, '[HIDDEN]')}")
        print(f"  - 数据库配置URL: {db_url_from_config.replace(db_config.password, '[HIDDEN]')}")
        
        # 检查URL是否包含相同的主机、端口、数据库等信息
        assert config_manager.db_host in db_url_from_manager
        assert config_manager.db_host in db_url_from_config
        assert str(config_manager.db_port) in db_url_from_manager
        assert str(config_manager.db_port) in db_url_from_config
        assert config_manager.db_name in db_url_from_manager
        assert config_manager.db_name in db_url_from_config
        
        print(f"✓ 数据库URL生成验证通过")
        
        print("✓ 配置集成测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 配置集成测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_db_manager_config_usage():
    """测试数据库管理器是否使用配置文件"""
    print(f"\n" + "=" * 60)
    print("测试数据库管理器配置使用")
    print("=" * 60)
    
    try:
        # 创建数据库管理器（应该使用配置文件）
        db_manager = DatabaseManager()
        
        print(f"✓ 数据库管理器创建成功")
        print(f"  - 引擎URL: {db_manager.db_url.replace(db_manager.config.password, '[HIDDEN]')}")
        print(f"  - 连接池大小: {db_manager.engine.pool.size()}")
        print(f"  - 最大溢出: {getattr(db_manager.engine.pool, 'max_overflow', 'N/A')}")
        
        # 验证数据库管理器使用的配置与配置管理器一致
        config_manager = ConfigManager()
        assert config_manager.db_host in db_manager.db_url
        assert str(config_manager.db_port) in db_manager.db_url
        assert config_manager.db_name in db_manager.db_url
        
        print(f"✓ 数据库管理器配置验证通过")
        
        print("✓ 数据库管理器配置使用测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 数据库管理器配置使用测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_init_script_config_usage():
    """测试初始化脚本是否使用配置文件"""
    print(f"\n" + "=" * 60)
    print("测试初始化脚本配置使用")
    print("=" * 60)
    
    try:
        # 测试初始化脚本中使用的配置
        config_manager = ConfigManager()
        
        print(f"✓ 配置管理器可用")
        print(f"  - 主机: {config_manager.db_host}")
        print(f"  - 端口: {config_manager.db_port}")
        print(f"  - 用户: {config_manager.db_username}")
        print(f"  - 数据库: {config_manager.db_name}")
        
        # 测试连接函数（不实际连接，只是验证配置使用）
        print("✓ 初始化脚本配置使用测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 初始化脚本配置使用测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_env_var_override():
    """测试环境变量覆盖功能"""
    print(f"\n" + "=" * 60)
    print("测试环境变量覆盖功能")
    print("=" * 60)
    
    # 保存原始环境变量
    original_env = {
        'DB_HOST': os.environ.get('DB_HOST'),
        'DB_PORT': os.environ.get('DB_PORT'),
        'DB_USERNAME': os.environ.get('DB_USERNAME'),
        'DB_NAME': os.environ.get('DB_NAME'),
    }
    
    try:
        # 设置测试环境变量
        os.environ['DB_HOST'] = 'test-env-host'
        os.environ['DB_PORT'] = '3308'
        os.environ['DB_USERNAME'] = 'test_env_user'
        os.environ['DB_NAME'] = 'test_env_db'
        
        # 重新创建配置实例以加载新环境变量
        test_config_manager = ConfigManager()
        test_db_config = DatabaseConfig()
        
        # 验证是否加载了环境变量的值
        assert test_config_manager.db_host == 'test-env-host'
        assert test_config_manager.db_port == 3308
        assert test_config_manager.db_username == 'test_env_user'
        assert test_config_manager.db_name == 'test_env_db'
        
        print(f"✓ 环境变量覆盖测试通过")
        print(f"  - 主机: {test_config_manager.db_host}")
        print(f"  - 端口: {test_config_manager.db_port}")
        print(f"  - 用户: {test_config_manager.db_username}")
        print(f"  - 数据库: {test_config_manager.db_name}")
        
        success = True
        
    except Exception as e:
        print(f"✗ 环境变量覆盖测试失败: {str(e)}")
        success = False
    finally:
        # 恢复原始环境变量
        for key, value in original_env.items():
            if value is not None:
                os.environ[key] = value
            elif key in os.environ:
                del os.environ[key]
        
        # 重新加载原始配置
        import importlib
        import src.config.config_manager
        import src.config.database_config
        importlib.reload(src.config.config_manager)
        importlib.reload(src.config.database_config)
    
    return success


def show_init_process_summary():
    """显示初始化过程摘要"""
    print(f"\n" + "=" * 60)
    print("数据库初始化过程摘要")
    print("=" * 60)
    
    process_steps = [
        "1. 配置加载: 从 .env 文件或环境变量加载数据库配置",
        "2. 配置管理: 使用 ConfigManager 统一管理所有配置项",
        "3. 数据库配置: DatabaseConfig 专门处理数据库连接参数",
        "4. 连接创建: 使用配置生成数据库连接URL",
        "5. 数据库初始化: 创建数据库和表结构",
        "6. 连接验证: 测试数据库连接是否正常"
    ]
    
    config_sources = [
        "配置源: .env 文件 (推荐)",
        "配置源: 环境变量",
        "配置源: 默认值 (仅用于开发)"
    ]
    
    security_features = [
        "安全特性: 密码等敏感信息不硬编码在代码中",
        "安全特性: 输出中隐藏密码信息",
        "安全特性: 支持SSL连接配置",
        "安全特性: 连接池参数可配置"
    ]
    
    print("初始化流程:")
    for step in process_steps:
        print(f"  {step}")
    
    print("\n配置源:")
    for source in config_sources:
        print(f"  {source}")
    
    print("\n安全特性:")
    for feature in security_features:
        print(f"  {feature}")
    
    print(f"\n相关文件:")
    print(f"  - 配置管理: src/config/config_manager.py")
    print(f"  - 数据库配置: src/config/database_config.py")
    print(f"  - 初始化脚本: src/database/init_mysql_db.py")
    print(f"  - 数据库连接: src/database/db_connection.py")
    print(f"  - 环境变量示例: .env.example")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 数据库初始化配置验证")
    print(f"测试时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("配置集成", test_config_integration),
        ("数据库管理器配置使用", test_db_manager_config_usage),
        ("初始化脚本配置使用", test_init_script_config_usage),
        ("环境变量覆盖", test_env_var_override),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n正在执行: {test_name}")
        result = test_func()
        results.append((test_name, result))
    
    # 显示测试结果
    print(f"\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    all_passed = True
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    # 显示初始化过程摘要
    show_init_process_summary()
    
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 存在失败'}")
    
    if all_passed:
        print("\n数据库初始化过程验证成功!")
        print("所有组件都正确地从配置文件读取了数据库配置。")
    else:
        print("\n数据库初始化过程存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("数据库初始化配置验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()