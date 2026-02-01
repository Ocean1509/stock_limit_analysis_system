#!/usr/bin/env python3
"""
测试修改后的fetch_limit_data函数，验证传入日期参数的功能
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_fetch_limit_data_with_date():
    """测试fetch_limit_data函数传入日期参数的功能"""
    print("=" * 60)
    print("测试fetch_limit_data函数传入日期参数的功能")
    print("=" * 60)
    
    try:
        # 创建采集器实例
        collector = AkShareCollector()
        success = collector.initialize()
        
        if not success:
            print("✗ 采集器初始化失败")
            return
            
        print("✓ 采集器初始化成功")
        
        # 测试使用特定日期
        # 注意：使用一个可能的历史交易日，比如2026年1月8日
        test_date = datetime(2026, 1, 8)  # 使用一个过去的工作日
        
        print(f"\n正在测试日期: {test_date.strftime('%Y-%m-%d')}")
        
        try:
            # 测试获取指定日期的涨跌停数据
            limit_data = collector.fetch_limit_data("", test_date, test_date)
            
            print(f"✓ fetch_limit_data方法执行成功")
            print(f"  传入日期: {test_date.strftime('%Y-%m-%d')}")
            print(f"  返回数据条数: {len(limit_data)}")
            
            if limit_data:
                print(f"  数据示例 (前3条):")
                for i, data in enumerate(limit_data[:3]):
                    print(f"    {i+1}. {data.get('symbol')} {data.get('name')} - "
                          f"类型: {data.get('limit_type')}, 涨跌幅: {data.get('change_percent')}%, "
                          f"日期: {data.get('date')}")
            else:
                print("  指定日期没有涨跌停数据（可能因为该日期不是交易日或当日无涨跌停股票）")
                
        except Exception as e:
            print(f"✗ fetch_limit_data方法执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
        
        # 测试当前日期
        print(f"\n正在测试当前日期: {datetime.now().strftime('%Y-%m-%d')}")
        
        try:
            current_date = datetime.now()
            limit_data_current = collector.fetch_limit_data("", current_date, current_date)
            
            print(f"✓ fetch_limit_data方法执行成功 (当前日期)")
            print(f"  返回数据条数: {len(limit_data_current)}")
            
        except Exception as e:
            print(f"✗ fetch_limit_data方法执行失败 (当前日期): {str(e)}")
        
        print(f"\n✓ 日期参数传递功能测试完成")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def test_akshare_date_format():
    """测试AKShare日期格式"""
    print(f"\n" + "=" * 60)
    print("测试AKShare日期格式")
    print("=" * 60)
    
    try:
        import akshare as ak
        
        # 测试日期格式转换
        test_date = datetime(2026, 1, 8)
        date_str = test_date.strftime("%Y%m%d")
        print(f"日期格式转换: {test_date} -> {date_str}")
        
        # 尝试直接调用AKShare接口
        try:
            df = ak.stock_zt_pool_em(date=date_str)
            print(f"✓ AKShare接口调用成功，返回数据条数: {len(df)}")
            if not df.empty:
                print(f"  示例数据: {df.iloc[0]['代码']} {df.iloc[0]['名称']}")
        except Exception as e:
            print(f"✗ AKShare接口调用失败: {str(e)}")
        
        print(f"✓ AKShare日期格式测试完成")
        
    except Exception as e:
        print(f"✗ AKShare日期格式测试失败: {str(e)}")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - fetch_limit_data日期参数功能测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_akshare_date_format()
    test_fetch_limit_data_with_date()
    
    print("\n" + "=" * 60)
    print("fetch_limit_data日期参数功能测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()