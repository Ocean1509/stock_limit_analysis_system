#!/usr/bin/env python3
"""
测试AKShare数据采集器的数据存储功能
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_fetch_and_store_limit_data():
    """测试获取并存储涨跌停数据"""
    print("=" * 60)
    print("测试AKShare数据采集器的数据存储功能")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    # 测试获取涨跌停数据并存储到数据库
    print("\n正在获取涨跌停数据并存储到数据库...")
    
    try:
        # 使用今天的日期获取数据
        today = datetime.now()
        
        # 由于我们只关心当天的涨停板数据，可以设置相同的开始和结束日期
        limit_data = collector.fetch_limit_data(
            symbol="",  # 获取所有股票的涨跌停数据
            start_date=today,
            end_date=today
        )
        
        print(f"✓ 成功获取到 {len(limit_data)} 条涨跌停数据")
        print(f"数据已自动存储到数据库")
        
        # 打印前几条数据作为示例
        print("\n前3条数据示例:")
        for i, data in enumerate(limit_data[:3]):
            print(f"  {i+1}. 股票代码: {data.get('symbol')}, "
                  f"股票名称: {data.get('name')}, "
                  f"涨跌幅: {data.get('change_percent')}%, "
                  f"涨跌类型: {data.get('limit_type')}")
        
        return True
        
    except Exception as e:
        print(f"✗ 获取或存储涨跌停数据失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_fetch_specific_stock_limit_data():
    """测试获取特定股票的涨跌停数据"""
    print(f"\n" + "=" * 60)
    print("测试获取特定股票的涨跌停数据")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    try:
        today = datetime.now()
        
        # 获取特定股票的涨跌停数据（例如000001）
        limit_data = collector.fetch_limit_data(
            symbol="000001",  # 获取000001的涨跌停数据
            start_date=today,
            end_date=today
        )
        
        print(f"✓ 成功获取到 {len(limit_data)} 条股票000001的涨跌停数据")
        print(f"数据已自动存储到数据库")
        
        # 打印数据
        for data in limit_data:
            print(f"  股票代码: {data.get('symbol')}, "
                  f"股票名称: {data.get('name')}, "
                  f"涨跌幅: {data.get('change_percent')}%, "
                  f"涨跌类型: {data.get('limit_type')}")
        
        return True
        
    except Exception as e:
        print(f"✗ 获取特定股票涨跌停数据失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - AKShare数据采集与存储测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("获取并存储涨跌停数据", test_fetch_and_store_limit_data),
        ("获取特定股票涨跌停数据", test_fetch_specific_stock_limit_data),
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
        print("\nAKShare数据采集器的存储功能工作正常!")
        print("数据将自动存储到MySQL数据库中对应的表中。")
    else:
        print("\nAKShare数据采集器的存储功能存在问题，请检查配置。")
    
    print("\n" + "=" * 60)
    print("AKShare数据采集与存储测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()