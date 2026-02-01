#!/usr/bin/env python3
"""
测试数据库凭证配置
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.database_config import DatabaseConfig
from src.config.config_manager import ConfigManager


def test_config_manager():
    """测试配置管理器"""
    print("=" * 60)
    print("测试配置管理器")
    print("=" * 60)
    
    try:
        config = ConfigManager()
        
        print(f"环境: {config.environment}")
        print(f"数据库主机: {config.db_host}")
        print(f"数据库端口: {config.db_port}")
        print(f"数据库用户: {config.db_username}")
        print(f"数据库名: {config.db_name}")
        print(f"连接池大小: {config.db_pool_size}")
        print(f"最大溢出: {config.db_max_overflow}")
        
        # 测试数据库URL生成
        db_url = config.get_database_url()
        hidden_url = db_url.replace(config.db_password, '[HIDDEN]')
        print(f"数据库URL: {hidden_url}")
        
        # 验证配置
        is_valid = config.validate_config()
        print(f"配置有效性: {'有效' if is_valid else '无效'}")
        
        print("✓ 配置管理器测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 配置管理器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_database_config():
    """测试数据库配置"""
    print(f"\n" + "=" * 60)
    print("测试数据库配置")
    print("=" * 60)
    
    try:
        db_config = DatabaseConfig()
        
        print(f"主机: {db_config.host}")
        print(f"端口: {db_config.port}")
        print(f"用户名: {db_config.username}")
        print(f"数据库: {db_config.database}")
        print(f"字符集: {db_config.charset}")
        
        # 测试URL生成
        mysql_url = db_config.get_mysql_url()
        hidden_url = mysql_url.replace(db_config.password, '[HIDDEN]')
        print(f"MySQL URL: {hidden_url}")
        
        # 测试获取凭证
        credentials = db_config.get_credentials()
        print(f"凭证信息: {list(credentials.keys())}")
        
        # 验证配置
        is_valid = db_config.validate_config()
        print(f"配置有效性: {'有效' if is_valid else '无效'}")
        
        print("✓ 数据库配置测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 数据库配置测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_env_vars_loading():
    """测试环境变量加载"""
    print(f"\n" + "=" * 60)
    print("测试环境变量加载")
    print("=" * 60)
    
    # 保存原始环境变量
    original_env = {
        'DB_HOST': os.environ.get('DB_HOST'),
        'DB_PORT': os.environ.get('DB_PORT'),
        'DB_USERNAME': os.environ.get('DB_USERNAME'),
        'DB_PASSWORD': os.environ.get('DB_PASSWORD'),
        'DB_NAME': os.environ.get('DB_NAME'),
    }
    
    try:
        # 设置测试环境变量
        os.environ['DB_HOST'] = 'test.mysql.host'
        os.environ['DB_PORT'] = '3307'
        os.environ['DB_USERNAME'] = 'test_user'
        os.environ['DB_PASSWORD'] = 'test_password'
        os.environ['DB_NAME'] = 'test_database'
        
        # 重新创建配置实例以加载新环境变量
        test_config = ConfigManager()
        test_db_config = DatabaseConfig()
        
        print(f"测试主机: {test_config.db_host}")
        print(f"测试端口: {test_config.db_port}")
        print(f"测试用户名: {test_config.db_username}")
        print(f"测试数据库: {test_config.db_name}")
        
        # 验证是否正确加载了环境变量
        assert test_config.db_host == 'test.mysql.host'
        assert test_config.db_port == 3307
        assert test_config.db_username == 'test_user'
        assert test_config.db_name == 'test_database'
        
        print("✓ 环境变量加载测试通过")
        success = True
        
    except Exception as e:
        print(f"✗ 环境变量加载测试失败: {str(e)}")
        success = False
    finally:
        # 恢复原始环境变量
        for key, value in original_env.items():
            if value is not None:
                os.environ[key] = value
            elif key in os.environ:
                del os.environ[key]
    
    return success


def show_security_features():
    """展示安全特性"""
    print(f"\n" + "=" * 60)
    print("数据库配置安全特性")
    print("=" * 60)
    
    features = [
        "✓ 敏感信息分离: 数据库账号密码等敏感信息通过环境变量管理",
        "✓ 配置集中化: 所有配置项集中在配置管理器中统一管理",
        "✓ 环境隔离: 支持不同环境（开发、测试、生产）的配置隔离",
        "✓ 默认安全: 不在代码中硬编码任何敏感信息",
        "✓ 安全输出: 在日志和输出中隐藏密码等敏感信息",
        "✓ 配置验证: 提供配置有效性验证，防止错误配置",
        "✓ 灵活扩展: 支持多种数据库类型和连接参数配置",
        "✓ 加载保护: 支持配置加载失败时的安全回退机制"
    ]
    
    for feature in features:
        print(feature)
    
    print(f"\n配置文件位置:")
    print("  - 配置管理器: src/config/config_manager.py")
    print("  - 数据库配置: src/config/database_config.py")
    print("  - 环境变量示例: .env.example")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 数据库凭证配置测试")
    print(f"测试时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("配置管理器", test_config_manager),
        ("数据库配置", test_database_config),
        ("环境变量加载", test_env_vars_loading),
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
    
    # 显示安全特性
    show_security_features()
    
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 存在失败'}")
    
    if all_passed:
        print("\n数据库凭证配置系统工作正常!")
        print("敏感信息已安全地通过配置管理器进行管理。")
    else:
        print("\n数据库凭证配置系统存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("数据库凭证配置测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()