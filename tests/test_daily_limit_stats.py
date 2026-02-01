#!/usr/bin/env python3
"""
测试文件：验证每日涨跌停统计数据模块
"""

import asyncio
import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.daily_limit_stats import DailyLimitStats, get_daily_limit_statistics


async def test_daily_limit_stats():
    """测试每日涨跌停统计数据模块"""
    print("=" * 60)
    print("测试每日涨跌停统计数据模块")
    print("=" * 60)
    
    try:
        # 创建涨跌停统计数据对象
        stats = DailyLimitStats()
        print("✓ 涨跌停统计数据对象创建成功")
        
        # 测试获取指定日期的涨跌停数据
        target_date = datetime(2026, 1, 9)  # 使用我们之前测试的日期
        print(f"\n正在获取 {target_date.strftime('%Y-%m-%d')} 的涨跌停统计数据...")
        
        daily_data = stats.get_daily_limit_data(target_date)
        
        print(f"✓ 成功获取涨跌停统计数据")
        print(f"  日期: {daily_data['date']}")
        print(f"  涨停数量: {daily_data['total_limit_up_count']}")
        print(f"  跌停数量: {daily_data['total_limit_down_count']}")
        print(f"  涨跌停总数: {daily_data['market_summary']['total_limit_count']}")
        
        # 显示涨停股票信息
        print(f"\n涨停股票详情 (共 {len(daily_data['limit_up_stocks'])} 只):")
        print("-" * 100)
        print(f"{'股票代码':<10} {'股票名称':<15} {'涨幅%':<10} {'收盘价':<10} {'成交量':<12} {'板块':<10}")
        print("-" * 100)
        
        for stock in daily_data['limit_up_stocks'][:10]:  # 显示前10只
            prefix = stock['symbol'][:2]
            if prefix in ['00', '30']:
                sector = '深市' if prefix == '00' else '创业'
            elif prefix == '60':
                sector = '沪市'
            elif prefix == '68':
                sector = '科创'
            else:
                sector = '其他'
                
            print(f"{stock['symbol']:<10} {stock['name']:<15} {stock['change_percent']:<10.2f} "
                  f"{stock['close_price']:<10.2f} {stock['volume']:<12} {sector:<10}")
        
        if len(daily_data['limit_up_stocks']) > 10:
            print(f"... 还有 {len(daily_data['limit_up_stocks']) - 10} 只涨停股票")
        
        # 显示市场摘要
        summary = daily_data['market_summary']
        print(f"\n市场摘要:")
        print(f"  涨停股票按板块分布: {summary['limit_up_by_sector']}")
        print(f"  平均涨幅: {summary['average_up_change']:.2f}%")
        print(f"  总涨跌停数量: {summary['total_limit_count']}")
        
        # 测试便捷函数
        print(f"\n测试便捷函数...")
        today_stats = get_daily_limit_statistics(target_date)
        print(f"✓ 便捷函数获取数据成功，涨停数量: {today_stats['total_limit_up_count']}")
        
        # 测试获取涨停排行榜
        print(f"\n测试涨停排行榜功能...")
        top_limit_stocks = stats.get_top_limit_stocks('up', 5)
        print(f"涨停排行榜 (前5名):")
        print("-" * 80)
        print(f"{'排名':<4} {'股票代码':<10} {'股票名称':<15} {'涨幅%':<10} {'收盘价':<10} {'成交量':<12}")
        print("-" * 80)
        
        for i, stock in enumerate(top_limit_stocks, 1):
            print(f"{i:<4} {stock['symbol']:<10} {stock['name']:<15} {stock['change_percent']:<10.2f} "
                  f"{stock['close_price']:<10.2f} {stock['volume']:<12}")
        
        print(f"\n✓ 所有测试通过！涨跌停统计数据模块功能正常")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


async def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 每日涨跌停统计数据模块测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    await test_daily_limit_stats()
    
    print("\n" + "=" * 60)
    print("每日涨跌停统计数据模块测试完成")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())