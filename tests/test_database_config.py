#!/usr/bin/env python3
"""
测试数据库配置
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.database_config import DatabaseConfig


def test_database_config():
    """测试数据库配置"""
    print("=" * 60)
    print("测试数据库配置")
    print("=" * 60)
    
    try:
        # 获取配置实例
        config = DatabaseConfig()
        
        print(f"数据库主机: {config.DB_HOST}")
        print(f"数据库端口: {config.DB_PORT}")
        print(f"数据库用户: {config.DB_USER}")
        print(f"数据库名: {config.DB_NAME}")
        print(f"字符集: {config.DB_CHARSET}")
        print(f"连接池大小: {config.POOL_SIZE}")
        print(f"最大溢出: {config.MAX_OVERFLOW}")
        print(f"调试模式: {config.ECHO_SQL}")
        
        # 测试URL生成
        mysql_url = config.get_mysql_url()
        hidden_url = mysql_url.replace(config.DB_PASSWORD, '[HIDDEN]')
        print(f"MySQL连接URL: {hidden_url}")
        
        # 测试不带数据库名的URL
        mysql_url_no_db = config.get_mysql_url_no_db()
        hidden_url_no_db = mysql_url_no_db.replace(config.DB_PASSWORD, '[HIDDEN]')
        print(f"MySQL连接URL(无数据库名): {hidden_url_no_db}")
        
        # 测试通用数据库URL
        db_url = config.get_database_url()
        hidden_db_url = db_url.replace(config.DB_PASSWORD, '[HIDDEN]')
        print(f"通用数据库URL: {hidden_db_url}")
        
        print("✓ 数据库配置加载成功")
        
        # 验证配置
        is_valid = config.validate_config()
        print(f"✓ 配置验证: {'通过' if is_valid else '失败'}")
        
        if not is_valid:
            print("✗ 配置验证失败，请检查配置参数")
            return False
        
        # 获取配置摘要
        summary = config.get_config_summary()
        print(f"✓ 配置摘要获取成功")
        print(f"  配置详情: {summary}")
        
        print("✓ 数据库配置测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 数据库配置测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_env_vars():
    """测试环境变量配置"""
    print(f"\n" + "=" * 60)
    print("测试环境变量配置")
    print("=" * 60)
    
    # 设置一些测试环境变量
    original_values = {
        'DB_HOST': os.environ.get('DB_HOST'),
        'DB_PORT': os.environ.get('DB_PORT'),
        'DB_USER': os.environ.get('DB_USER'),
        'DB_PASSWORD': os.environ.get('DB_PASSWORD'),
        'DB_NAME': os.environ.get('DB_NAME'),
        'DB_POOL_SIZE': os.environ.get('DB_POOL_SIZE'),
        'ECHO_SQL': os.environ.get('ECHO_SQL'),
    }
    
    try:
        # 设置测试值
        os.environ['DB_HOST'] = 'test_host'
        os.environ['DB_PORT'] = '3307'
        os.environ['DB_USER'] = 'test_user'
        os.environ['DB_PASSWORD'] = 'test_password'
        os.environ['DB_NAME'] = 'test_db'
        os.environ['DB_POOL_SIZE'] = '15'
        os.environ['ECHO_SQL'] = 'True'
        
        # 重新导入以获取新值
        import importlib
        import src.config.database_config
        importlib.reload(src.config.database_config)
        from src.config.database_config import DatabaseConfig as TestConfig
        
        test_config = TestConfig()
        
        print(f"测试主机: {test_config.DB_HOST}")
        print(f"测试端口: {test_config.DB_PORT}")
        print(f"测试用户: {test_config.DB_USER}")
        print(f"测试数据库: {test_config.DB_NAME}")
        print(f"测试连接池大小: {test_config.POOL_SIZE}")
        print(f"测试调试模式: {test_config.ECHO_SQL}")
        
        # 验证是否正确加载了环境变量
        assert test_config.DB_HOST == 'test_host'
        assert test_config.DB_PORT == 3307
        assert test_config.DB_USER == 'test_user'
        assert test_config.DB_NAME == 'test_db'
        assert test_config.POOL_SIZE == 15
        assert test_config.ECHO_SQL == True
        
        print("✓ 环境变量配置测试通过")
        
    except Exception as e:
        print(f"✗ 环境变量配置测试失败: {str(e)}")
        return False
    finally:
        # 恢复原始值
        for key, value in original_values.items():
            if value is not None:
                os.environ[key] = value
            elif key in os.environ:
                del os.environ[key]
        
        # 重新加载原始配置
        import importlib
        importlib.reload(src.config.database_config)
    
    return True


def show_config_features():
    """展示配置特性"""
    print(f"\n" + "=" * 60)
    print("数据库配置特性")
    print("=" * 60)
    
    features = [
        "✓ 环境变量配置: 支持通过环境变量自定义配置",
        "✓ MySQL连接池: 支持连接池管理，提高性能",
        "✓ 连接超时设置: 包含连接、读取、写入超时控制",
        "✓ 字符集配置: 使用utf8mb4支持完整Unicode字符",
        "✓ 配置验证: 提供配置有效性验证功能",
        "✓ 多数据库支持: 支持MySQL和SQLite等数据库类型",
        "✓ 环境区分: 支持开发、测试、生产环境配置",
        "✓ 调试模式: 支持SQL语句输出调试",
        "✓ 连接参数: 包含连接池大小、溢出、回收等参数",
        "✓ 安全配置: 密码等敏感信息通过环境变量管理"
    ]
    
    for feature in features:
        print(feature)
    
    print(f"\n配置文件位置: src/config/database_config.py")
    print("此文件集中管理所有数据库相关配置，便于维护和部署。")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 数据库配置测试")
    print(f"测试时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("数据库配置", test_database_config),
        ("环境变量配置", test_env_vars),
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
    
    # 显示配置特性
    show_config_features()
    
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 存在失败'}")
    
    if all_passed:
        print("\n数据库配置系统工作正常!")
        print("现在可以使用统一的配置管理系统来管理数据库连接了。")
    else:
        print("\n数据库配置系统存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("数据库配置测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()