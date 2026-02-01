#!/usr/bin/env python3
"""
测试AKShare涨停板池接口
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_zt_pool_interface():
    """测试涨停板池接口"""
    print("=" * 60)
    print("测试AKShare涨停板池接口")
    print("=" * 60)
    
    try:
        # 创建采集器实例
        collector = AkShareCollector()
        print("✓ AkShareCollector实例创建成功")
        
        # 初始化采集器
        success = collector.initialize()
        if success:
            print("✓ AkShare采集器初始化成功")
        else:
            print("✗ AkShare采集器初始化失败")
            return
        
        # 测试新的fetch_limit_data方法
        print("\n正在测试fetch_limit_data方法...")
        
        # 使用今天的日期作为测试
        today = datetime.now()
        
        try:
            limit_data = collector.fetch_limit_data("", today, today)  # 空字符串表示获取所有涨停股票
            print(f"✓ fetch_limit_data方法执行成功")
            print(f"  返回数据条数: {len(limit_data)}")
            
            if limit_data:
                print(f"  数据示例 (前3条):")
                for i, data in enumerate(limit_data[:3]):
                    print(f"    {i+1}. {data.get('symbol')} {data.get('name')} "
                          f"类型:{data.get('limit_type')} 涨跌幅:{data.get('change_percent')}%")
            else:
                print("  当前日期没有涨跌停数据（可能因为是非交易日或当天无涨跌停股票）")
                
        except Exception as e:
            print(f"✗ fetch_limit_data方法执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
        
        print(f"\n✓ 涨停板池接口测试完成")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - AKShare涨停板池接口测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_zt_pool_interface()
    
    print("\n" + "=" * 60)
    print("AKShare涨停板池接口测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()