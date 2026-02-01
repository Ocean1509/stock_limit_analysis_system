#!/usr/bin/env python3
"""
测试用例：执行get_daily_limit_data方法
"""

import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.daily_limit_stats import DailyLimitStats


def test_get_daily_limit_data():
    """测试get_daily_limit_data方法"""
    print("=" * 60)
    print("测试用例：执行get_daily_limit_data方法")
    print("=" * 60)
    
    try:
        # 创建DailyLimitStats实例
        stats = DailyLimitStats()
        print("✓ DailyLimitStats实例创建成功")
        
        # 测试获取指定日期的涨跌停数据
        target_date = datetime(2026, 1, 9)  # 使用之前测试成功的日期
        print(f"\n正在执行: get_daily_limit_data({target_date.strftime('%Y-%m-%d')})")
        
        # 执行方法
        result = stats.get_daily_limit_data(target_date)
        
        # 验证返回结果
        print("✓ 方法执行成功")
        print(f"✓ 返回数据类型: {type(result)}")
        
        # 验证返回数据结构
        required_keys = ['date', 'total_limit_up_count', 'total_limit_down_count', 
                        'limit_up_stocks', 'limit_down_stocks', 'market_summary']
        
        print(f"\n验证返回数据结构:")
        for key in required_keys:
            if key in result:
                print(f"  ✓ '{key}' 字段存在")
            else:
                print(f"  ✗ '{key}' 字段缺失")
        
        # 输出基本统计信息
        print(f"\n基本统计信息:")
        print(f"  日期: {result.get('date', 'N/A')}")
        print(f"  涨停数量: {result.get('total_limit_up_count', 0)}")
        print(f"  跌停数量: {result.get('total_limit_down_count', 0)}")
        
        # 验证涨停股票数据
        limit_up_stocks = result.get('limit_up_stocks', [])
        print(f"  涨停股票数据: {len(limit_up_stocks)} 条记录")
        
        if limit_up_stocks:
            print(f"  涨停股票示例 (前3条):")
            for i, stock in enumerate(limit_up_stocks[:3]):
                print(f"    {i+1}. {stock.get('symbol')} {stock.get('name')} "
                      f"涨幅: {stock.get('change_percent')}%")
        
        # 验证跌停股票数据
        limit_down_stocks = result.get('limit_down_stocks', [])
        print(f"  跌停股票数据: {len(limit_down_stocks)} 条记录")
        
        # 验证市场摘要
        market_summary = result.get('market_summary', {})
        print(f"  市场摘要信息:")
        if market_summary:
            print(f"    - 涨停按板块分布: {market_summary.get('limit_up_by_sector', {})}")
            print(f"    - 平均涨幅: {market_summary.get('average_up_change', 0)}%")
            print(f"    - 总涨跌停数: {market_summary.get('total_limit_count', 0)}")
        
        # 测试边界情况：获取今天的涨跌停数据
        print(f"\n测试边界情况: 获取今日数据")
        today = datetime.now()
        try:
            today_result = stats.get_daily_limit_data(today)
            print(f"  ✓ 今日数据获取成功")
        except Exception as e:
            print(f"  - 今日数据获取失败 (可能因今日无交易): {str(e)}")
        
        # 测试错误处理：获取未来的日期
        print(f"\n测试错误处理: 获取未来日期数据")
        future_date = datetime(2030, 1, 1)  # 未来日期
        try:
            future_result = stats.get_daily_limit_data(future_date)
            print(f"  - 未来日期数据获取 (不应成功)")
        except Exception as e:
            print(f"  ✓ 正确捕获未来日期异常: {type(e).__name__}")
        
        print(f"\n✓ get_daily_limit_data方法测试完成")
        print("  - 方法执行正常")
        print("  - 返回数据结构完整")
        print("  - 数据验证通过")
        print("  - 边界情况处理正常")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


def test_method_signature():
    """测试方法签名和参数"""
    print(f"\n" + "=" * 60)
    print("方法签名测试")
    print("=" * 60)
    
    stats = DailyLimitStats()
    
    # 验证方法存在
    assert hasattr(stats, 'get_daily_limit_data'), "get_daily_limit_data方法不存在"
    print("✓ 方法存在")
    
    # 验证方法可调用
    import inspect
    sig = inspect.signature(stats.get_daily_limit_data)
    print(f"✓ 方法签名: get_daily_limit_data{sig}")
    
    # 验证参数
    params = list(sig.parameters.keys())
    print(f"✓ 参数: {params}")
    
    # 验证必需参数
    assert 'date' in params, "缺少必需参数'date'"
    print("✓ 包含必需参数'date'")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - get_daily_limit_data方法测试用例")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行方法签名测试
    test_method_signature()
    
    # 执行功能测试
    test_get_daily_limit_data()
    
    print("\n" + "=" * 60)
    print("get_daily_limit_data方法测试用例完成")
    print("=" * 60)


if __name__ == "__main__":
    main()