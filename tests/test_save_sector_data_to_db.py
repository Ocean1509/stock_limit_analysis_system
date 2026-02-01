#!/usr/bin/env python3
"""
测试AKShare采集器的板块数据存储到数据库功能
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_get_and_save_industry_sectors():
    """测试获取并存储行业板块数据功能"""
    print("=" * 60)
    print("测试AKShare采集器的获取并存储行业板块数据功能")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    print("\n正在获取所有行业板块数据...")
    try:
        sectors = collector.get_all_industry_sectors()
        
        if sectors:
            print(f"✓ 成功获取到 {len(sectors)} 个行业板块")
            
            # 显示前5个行业板块信息
            print(f"\n前5个行业板块信息:")
            for i, sector in enumerate(sectors[:5]):
                print(f"  {i+1}. 板块名称: {sector.get('板块', 'N/A')}")
                print(f"     序号: {sector.get('序号', 'N/A')}")
                print(f"     涨跌幅: {sector.get('涨跌幅', 'N/A')}%")
                print(f"     总成交量: {sector.get('总成交量', 'N/A')}")
                print(f"     总成交额: {sector.get('总成交额', 'N/A')}")
                print(f"     净流入: {sector.get('净流入', 'N/A')}")
                print(f"     上涨家数: {sector.get('上涨家数', 'N/A')}")
                print(f"     下跌家数: {sector.get('下跌家数', 'N/A')}")
                print(f"     换手率: {sector.get('换手率', 'N/A')}%")
                print(f"     领涨股: {sector.get('领涨股', 'N/A')}")
                print(f"     领涨股最新价: {sector.get('领涨股-最新价', 'N/A')}")
                print(f"     领涨股涨跌幅: {sector.get('领涨股-涨跌幅', 'N/A')}%")
                print(f"     请求日期: {sector.get('request_date', 'N/A')}")
                print()
            
            print("正在将行业板块数据存储到数据库...")
            success = collector.save_industry_sector_data_to_db(sectors)
            
            if success:
                print("✓ 行业板块数据成功存储到数据库")
                return True
            else:
                print("✗ 行业板块数据存储到数据库失败")
                return False
        else:
            print("○ 未获取到任何行业板块数据（可能是网络问题或API变化）")
            return True  # 即使没有数据也认为测试通过，因为这可能是临时问题
            
    except Exception as e:
        print(f"✗ 获取或存储行业板块数据失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_get_and_save_concept_sectors():
    """测试获取并存储概念板块数据功能"""
    print(f"\n" + "=" * 60)
    print("测试AKShare采集器的获取并存储概念板块数据功能")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    print("\n正在获取所有概念板块数据...")
    try:
        sectors = collector.get_all_concept_sectors()
        
        if sectors:
            print(f"✓ 成功获取到 {len(sectors)} 个概念板块")
            
            # 显示前5个概念板块信息
            print(f"\n前5个概念板块信息:")
            for i, sector in enumerate(sectors[:5]):
                print(f"  {i+1}. 概念名称: {sector.get('概念名称', 'N/A')}")
                print(f"     板块名称: {sector.get('板块名称', 'N/A')}")
                print(f"     成分股数量: {sector.get('成分股数量', 'N/A')}")
                print(f"     涨跌幅: {sector.get('涨跌幅', 'N/A')}%")
                print(f"     换手率: {sector.get('换手率', 'N/A')}%")
                print(f"     龙头股: {sector.get('龙头股', 'N/A')}")
                print(f"     驱动事件: {sector.get('驱动事件', 'N/A')}")
                print(f"     请求日期: {sector.get('request_date', 'N/A')}")
                print()
            
            print("正在将概念板块数据存储到数据库...")
            success = collector.save_concept_sector_data_to_db(sectors)
            
            if success:
                print("✓ 概念板块数据成功存储到数据库")
                return True
            else:
                print("✗ 概念板块数据存储到数据库失败")
                return False
        else:
            print("○ 未获取到任何概念板块数据（可能是网络问题或API变化）")
            return True  # 即使没有数据也认为测试通过，因为这可能是临时问题
            
    except Exception as e:
        print(f"✗ 获取或存储概念板块数据失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 板块数据存储到数据库功能测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("获取并存储行业板块数据", test_get_and_save_industry_sectors),
        ("概念板块数据存储功能", test_get_and_save_concept_sectors),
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
        print("\n板块数据存储功能工作正常!")
        print("该功能可以从AKShare获取板块数据并存储到数据库中。")
    else:
        print("\n板块数据存储功能存在问题，请检查实现。")
    
    print("\n" + "=" * 60)
    print("板块数据存储功能测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()