#!/usr/bin/env python3
"""
测试AKShare升级后的功能
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import akshare as ak
from src.data_collection.akshare_collector import AkShareCollector


def test_akshare_version():
    """测试AKShare版本"""
    print("=" * 60)
    print("测试AKShare版本")
    print("=" * 60)
    
    try:
        print(f"AKShare版本: {ak.__version__}")
        
        # 检查是否为最新版本
        if ak.__version__ >= "1.18.12":
            print("✓ 版本符合要求 (>= 1.18.12)")
        else:
            print("✗ 版本不符合要求")
            
        # 测试基本功能
        print("\n测试基本功能...")
        stock_info = ak.stock_zh_a_spot_em()
        print(f"✓ 获取沪深A股实时行情成功，数据条数: {len(stock_info)}")
        
        if not stock_info.empty:
            print(f"  示例数据: {stock_info.iloc[0]['代码']} {stock_info.iloc[0]['名称']}")
        
        print(f"\n✓ AKShare版本测试完成")
        
    except Exception as e:
        print(f"✗ AKShare版本测试失败: {str(e)}")


def test_zt_pool_functionality():
    """测试涨停板池功能"""
    print(f"\n" + "=" * 60)
    print("测试涨停板池功能")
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
        else:
            print("  当前没有涨停股票（可能因为是非交易日或当天无涨停股票）")
        
        # 检查跌停板池接口
        if hasattr(ak, 'stock_dt_pool_em'):
            print("\n正在获取跌停板池数据...")
            dt_pool = ak.stock_dt_pool_em()
            print(f"✓ 跌停板池接口存在")
            print(f"  数据条数: {len(dt_pool)}")
        else:
            print("\n- 未发现跌停板池接口")
        
        print(f"\n✓ 涨停板池功能测试完成")
        
    except Exception as e:
        print(f"✗ 涨停板池功能测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def test_collector_with_new_version():
    """测试采集器与新版本的兼容性"""
    print(f"\n" + "=" * 60)
    print("测试采集器与新版本兼容性")
    print("=" * 60)
    
    try:
        # 创建采集器实例
        collector = AkShareCollector()
        success = collector.initialize()
        
        if success:
            print("✓ 采集器初始化成功")
        else:
            print("✗ 采集器初始化失败")
            return
        
        # 测试获取涨停数据
        print("\n测试fetch_limit_data方法...")
        today = datetime.now()
        
        try:
            limit_data = collector.fetch_limit_data("", today, today)
            print(f"✓ fetch_limit_data方法执行成功")
            print(f"  返回数据条数: {len(limit_data)}")
            
            if limit_data:
                print(f"  示例数据 (前3条):")
                for i, data in enumerate(limit_data[:3]):
                    print(f"    {i+1}. {data.get('symbol')} {data.get('name')} "
                          f"类型:{data.get('limit_type')} 涨跌幅:{data.get('change_percent')}%")
            else:
                print("  当前日期没有涨跌停数据（可能因为非交易日）")
                
        except Exception as e:
            print(f"✗ fetch_limit_data方法执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
        
        print(f"\n✓ 采集器兼容性测试完成")
        
    except Exception as e:
        print(f"✗ 采集器兼容性测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - AKShare升级测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_akshare_version()
    test_zt_pool_functionality()
    test_collector_with_new_version()
    
    print("\n" + "=" * 60)
    print("AKShare升级测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()