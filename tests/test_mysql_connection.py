#!/usr/bin/env python3
"""
测试MySQL连接
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db_connection import DatabaseManager
from src.config.database_config import DatabaseConfig


def test_mysql_config():
    """测试MySQL配置"""
    print("=" * 60)
    print("测试MySQL配置")
    print("=" * 60)
    
    config = DatabaseConfig()
    print(f"数据库主机: {config.DB_HOST}")
    print(f"数据库端口: {config.DB_PORT}")
    print(f"数据库用户: {config.DB_USER}")
    print(f"数据库名: {config.DB_NAME}")
    print(f"字符集: {config.DB_CHARSET}")
    print(f"连接池大小: {config.POOL_SIZE}")
    print(f"最大溢出: {config.MAX_OVERFLOW}")
    
    mysql_url = config.get_mysql_url()
    hidden_url = mysql_url.replace(config.DB_PASSWORD, '[HIDDEN]')
    print(f"MySQL连接URL: {hidden_url}")
    
    print("✓ MySQL配置测试完成")


def test_mysql_connection():
    """测试MySQL连接"""
    print(f"\n" + "=" * 60)
    print("测试MySQL连接")
    print("=" * 60)
    
    try:
        # 创建数据库管理器
        db_manager = DatabaseManager()
        print("✓ 数据库管理器创建成功")
        
        # 测试连接
        if db_manager.test_connection():
            print("✓ MySQL连接测试成功")
            
            # 尝试获取MySQL版本
            from sqlalchemy import text
            with db_manager.get_session() as session:
                result = session.execute(text("SELECT VERSION()"))
                version = result.fetchone()
                if version:
                    print(f"✓ MySQL版本: {version[0]}")
        else:
            print("✗ MySQL连接测试失败")
            print("\n请确认:")
            print("- MySQL服务是否已启动")
            print("- 数据库连接参数是否正确")
            print("- 指定的数据库是否存在")
            return False
        
        print("✓ MySQL连接测试完成")
        return True
        
    except Exception as e:
        print(f"✗ MySQL连接测试异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_create_tables():
    """测试创建表"""
    print(f"\n" + "=" * 60)
    print("测试创建数据表")
    print("=" * 60)
    
    try:
        # 创建数据库管理器
        db_manager = DatabaseManager()
        print("✓ 数据库管理器创建成功")
        
        # 初始化数据库（创建表）
        db_manager.init_database()
        print("✓ 数据表创建成功")
        
        # 验证表是否创建成功
        from sqlalchemy import text
        with db_manager.get_session() as session:
            # 查询表信息
            result = session.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = DATABASE()
            """))
            
            tables = [row[0] for row in result.fetchall()]
            print(f"✓ 发现 {len(tables)} 个数据表:")
            for table in sorted(tables):
                print(f"  - {table}")
        
        print("✓ 数据表创建测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 数据表创建测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - MySQL连接测试")
    print(f"测试时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("MySQL配置", test_mysql_config),
        ("MySQL连接", test_mysql_connection),
        ("创建数据表", test_create_tables),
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
    
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 存在失败'}")
    
    if all_passed:
        print("\nMySQL数据库配置和连接测试成功!")
        print("现在可以正常使用MySQL数据库存储股票涨跌停数据了。")
    else:
        print("\nMySQL数据库配置或连接存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("MySQL连接测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()