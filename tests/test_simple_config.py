#!/usr/bin/env python3
"""
测试简化版配置系统
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.config_manager import SimpleConfig, get_config
from src.config.database_config import DatabaseConfig


def test_simple_config():
    """测试简化版配置"""
    print("=" * 60)
    print("测试简化版配置")
    print("=" * 60)
    
    try:
        config = SimpleConfig()
        
        print(f"数据库主机: {config.db_host}")
        print(f"数据库端口: {config.db_port}")
        print(f"数据库用户: {config.db_username}")
        print(f"数据库名: {config.db_name}")
        print(f"连接池大小: {config.db_pool_size}")
        print(f"环境: {config.environment}")
        
        # 测试数据库URL生成
        db_url = config.get_database_url()
        import re
        hidden_url = re.sub(r':([^:@]+)@', r':[HIDDEN]@', db_url)
        print(f"数据库URL: {hidden_url}")
        
        # 验证配置
        is_valid = config.validate_config()
        print(f"配置有效性: {'有效' if is_valid else '无效'}")
        
        print("✓ 简化版配置测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 简化版配置测试失败: {str(e)}")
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
        import re
        hidden_url = re.sub(r':([^:@]+)@', r':[HIDDEN]@', mysql_url)
        print(f"MySQL URL: {hidden_url}")
        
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


def test_env_loading():
    """测试环境变量加载"""
    print(f"\n" + "=" * 60)
    print("测试环境变量加载")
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
        os.environ['DB_HOST'] = 'test.simple.host'
        os.environ['DB_PORT'] = '3309'
        os.environ['DB_USERNAME'] = 'test_simple_user'
        os.environ['DB_NAME'] = 'test_simple_db'
        
        # 重新创建配置实例以加载新环境变量
        test_config = SimpleConfig()
        test_db_config = DatabaseConfig()
        
        print(f"测试主机: {test_config.db_host}")
        print(f"测试端口: {test_config.db_port}")
        print(f"测试用户名: {test_config.db_username}")
        print(f"测试数据库: {test_config.db_name}")
        
        # 验证是否正确加载了环境变量
        assert test_config.db_host == 'test.simple.host'
        assert test_config.db_port == 3309
        assert test_config.db_username == 'test_simple_user'
        assert test_config.db_name == 'test_simple_db'
        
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


def show_simplified_features():
    """展示简化版特性"""
    print(f"\n" + "=" * 60)
    print("简化版配置系统特性")
    print("=" * 60)
    
    features = [
        "✓ 专注数据库配置: 只处理数据库相关配置",
        "✓ 简洁架构: 从 .env 文件直接读取配置",
        "✓ 安全处理: 隐藏密码等敏感信息",
        "✓ 配置验证: 提供配置有效性验证",
        "✓ 连接池管理: 支持连接池参数配置",
        "✓ 环境支持: 支持不同环境配置",
        "✓ 依赖简单: 只依赖 .env 文件和 python-dotenv",
        "✓ 易于使用: 接口简洁明了"
    ]
    
    for feature in features:
        print(feature)
    
    print(f"\n配置文件位置:")
    print("  - 配置管理: src/config/config_manager.py")
    print("  - 数据库配置: src/config/database_config.py")
    print("  - 环境变量: .env")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 简化版配置系统测试")
    print(f"测试时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("简化版配置", test_simple_config),
        ("数据库配置", test_database_config),
        ("环境变量加载", test_env_loading),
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
    
    # 显示简化版特性
    show_simplified_features()
    
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 存在失败'}")
    
    if all_passed:
        print("\n简化版配置系统工作正常!")
        print("配置系统现在只从 .env 文件读取数据库配置，更加简单易用。")
    else:
        print("\n简化版配置系统存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("简化版配置系统测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()