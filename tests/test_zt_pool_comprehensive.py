#!/usr/bin/env python3
"""
综合测试AKShare涨停板池接口
"""

import sys
import os
import akshare as ak
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_direct_zt_pool():
    """直接测试AKShare的涨停板池接口"""
    print("=" * 60)
    print("直接测试AKShare涨停板池接口")
    print("=" * 60)
    
    try:
        print("正在获取涨停板池数据...")
        zt_pool = ak.stock_zt_pool_em()
        print(f"✓ 涨停板池接口调用成功")
        print(f"  数据条数: {len(zt_pool)}")
        
        if not zt_pool.empty:
            print(f"  数据列: {list(zt_pool.columns)}")
            print(f"  示例数据 (前3条):")
            for i, (_, row) in enumerate(zt_pool.head(3).iterrows()):
                print(f"    {i+1}. {row.get('代码', '')} {row.get('名称', '')} - "
                      f"最新价: {row.get('最新价', 0)}, 涨跌幅: {row.get('涨跌幅', 0)}%")
        
        # 检查是否有跌停板池接口
        if hasattr(ak, 'stock_dt_pool_em'):
            print("\n正在获取跌停板池数据...")
            dt_pool = ak.stock_dt_pool_em()
            print(f"✓ 跌停板池接口调用成功")
            print(f"  数据条数: {len(dt_pool)}")
            
            if not dt_pool.empty:
                print(f"  示例数据 (前3条):")
                for i, (_, row) in enumerate(dt_pool.head(3).iterrows()):
                    print(f"    {i+1}. {row.get('代码', '')} {row.get('名称', '')} - "
                          f"最新价: {row.get('最新价', 0)}, 涨跌幅: {row.get('涨跌幅', 0)}%")
        else:
            print("\n- 未发现跌停板池接口 stock_dt_pool_em")
        
        print(f"\n✓ 直接接口测试完成")
        
    except Exception as e:
        print(f"✗ 直接接口测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def test_collector_zt_pool():
    """测试采集器中的涨停板池接口"""
    print(f"\n" + "=" * 60)
    print("测试采集器中的涨停板池接口")
    print("=" * 60)
    
    try:
        # 创建采集器实例
        collector = AkShareCollector()
        success = collector.initialize()
        
        if not success:
            print("✗ 采集器初始化失败")
            return
            
        print("✓ 采集器初始化成功")
        
        # 测试获取涨跌停数据
        today = datetime.now()
        limit_data = collector.fetch_limit_data("", today, today)
        
        print(f"✓ fetch_limit_data方法调用成功")
        print(f"  返回数据条数: {len(limit_data)}")
        
        if limit_data:
            print(f"  返回数据字段: {list(limit_data[0].keys()) if limit_data else []}")
            print(f"  示例数据 (前3条):")
            for i, data in enumerate(limit_data[:3]):
                print(f"    {i+1}. {data.get('symbol')} {data.get('name')} - "
                      f"类型: {data.get('limit_type')}, 涨跌幅: {data.get('change_percent')}%")
        else:
            print("  当前日期没有涨跌停数据（可能因为是非交易日）")
        
        print(f"\n✓ 采集器接口测试完成")
        
    except Exception as e:
        print(f"✗ 采集器接口测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def compare_old_vs_new():
    """比较新旧方法的差异"""
    print(f"\n" + "=" * 60)
    print("新旧方法对比说明")
    print("=" * 60)
    
    print("旧方法:")
    print("  - 通过fetch_daily_data获取所有股票的日线数据")
    print("  - 逐个判断每只股票是否涨停/跌停")
    print("  - 效率低，需要处理大量不必要的数据")
    print("  - 依赖日线数据的准确性来判断涨跌停")
    
    print("\n新方法:")
    print("  - 直接使用AKShare的专用接口stock_zt_pool_em")
    print("  - 获取专门的涨停板池数据")
    print("  - 效率高，只获取需要的数据")
    print("  - 数据更准确，直接来自官方涨停板池")
    
    print("\n优势:")
    print("  ✓ 性能提升: 无需获取全部股票数据")
    print("  ✓ 准确性提高: 使用官方涨停板池数据")
    print("  ✓ 数据丰富: 包含连板数、封板时间等额外信息")
    print("  ✓ 维护性好: 代码更简洁清晰")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 涨停板池接口综合测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_direct_zt_pool()
    test_collector_zt_pool()
    compare_old_vs_new()
    
    print("\n" + "=" * 60)
    print("涨停板池接口综合测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()