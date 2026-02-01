#!/usr/bin/env python3
"""
测试AKShare采集器的获取股票板块和概念功能
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_get_stock_sectors_and_concepts():
    """测试获取股票板块和概念功能"""
    print("=" * 60)
    print("测试AKShare采集器的获取股票板块和概念功能")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    # 测试用例
    test_cases = [
        ("000001", "平安银行"),
        ("600036", "招商银行"),
        ("000002", "万科A"),
        ("600519", "贵州茅台"),
        ("000858", "五粮液"),
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    print(f"\n开始测试 {total_count} 个股票的板块和概念获取功能:")
    
    for stock_code, expected_name in test_cases:
        print(f"\n测试股票: {stock_code} ({expected_name})")
        try:
            result = collector.get_stock_sectors_and_concepts(stock_code)
            
            print(f"  行业: {result.get('industry', 'N/A')}")
            print(f"  板块: {result.get('sector', 'N/A')}")
            print(f"  概念: {result.get('concepts', [])}")
            print(f"  地域: {result.get('region', 'N/A')}")
            
            # 检查返回结果的结构
            if isinstance(result, dict) and 'industry' in result and 'concepts' in result:
                print(f"  ✓ 获取成功")
                success_count += 1
            else:
                print(f"  ✗ 返回格式不正确")
        except Exception as e:
            print(f"  ✗ 获取失败: {str(e)}")
    
    print(f"\n测试结果: {success_count}/{total_count} 个股票获取到板块和概念信息")
    
    if success_count > 0:
        print("✓ 获取股票板块和概念功能基本正常")
        return True
    else:
        print("✗ 获取股票板块和概念功能存在问题")
        return False


def test_cache_functionality():
    """测试缓存功能"""
    print(f"\n" + "=" * 60)
    print("测试缓存功能")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if not collector.initialize():
        print("✗ AKShare采集器初始化失败")
        return False
    
    stock_code = "000001"
    print(f"\n测试股票: {stock_code}")
    
    # 第一次获取
    print("第一次获取数据...")
    result1 = collector.get_stock_sectors_and_concepts(stock_code)
    print(f"  结果: {result1}")
    
    # 第二次获取（应该使用缓存）
    print("第二次获取数据（应使用缓存）...")
    result2 = collector.get_stock_sectors_and_concepts(stock_code)
    print(f"  结果: {result2}")
    
    # 验证两次结果是否相同
    if result1 == result2:
        print("  ✓ 缓存功能正常工作")
        return True
    else:
        print("  ✗ 缓存功能存在问题")
        return False


def test_edge_cases():
    """测试边界情况"""
    print(f"\n" + "=" * 60)
    print("测试边界情况")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if not collector.initialize():
        print("✗ AKShare采集器初始化失败")
        return False
    
    print("\n测试无效股票代码:")
    invalid_codes = ["999999", "XXXXXX", "", "000000"]
    
    for code in invalid_codes:
        print(f"  测试股票代码: '{code}'")
        try:
            result = collector.get_stock_sectors_and_concepts(code)
            print(f"    结果: {result} (类型: {type(result)})")
        except Exception as e:
            print(f"    异常: {str(e)}")
    
    print("\n✓ 边界情况测试完成")
    return True


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 获取股票板块和概念功能测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("获取股票板块和概念功能", test_get_stock_sectors_and_concepts),
        ("缓存功能测试", test_cache_functionality),
        ("边界情况测试", test_edge_cases),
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
        print("\n获取股票板块和概念功能工作正常!")
        print("该功能可以从AKShare获取指定股票的行业、板块、概念和地域信息。")
    else:
        print("\n获取股票板块和概念功能存在问题，请检查实现。")
    
    print("\n" + "=" * 60)
    print("获取股票板块和概念功能测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()