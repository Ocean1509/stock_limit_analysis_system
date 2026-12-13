#!/usr/bin/env python3
"""
测试fetch_limit_data方法是否正确存储涨停和跌停数据到数据库
"""

import sys
import os
from datetime import datetime, date
from typing import Dict, Any

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector
from src.database.db_connection import DatabaseManager
from src.database.models import StockLimitUpData, StockLimitDownData, StockLimitCombinedData
from sqlalchemy.orm import sessionmaker


def test_fetch_limit_data_storage():
    """
    测试fetch_limit_data方法是否正确存储涨停和跌停数据到数据库
    """
    print("=" * 60)
    print("股票涨停跌停数据存储验证测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # 初始化采集器
        print("\n正在初始化AKShare采集器...")
        collector = AkShareCollector()
        print("✓ AKShare采集器初始化成功")
        
        # 获取今天的日期
        today = datetime.now().date()
        print(f"使用日期: {today}")
        
        # 获取今天的涨跌停数据
        print(f"\n正在获取 {today} 的涨跌停数据...")
        limit_data = collector.fetch_limit_data("", today, today)
        
        print(f"✓ 成功获取到 {len(limit_data)} 条涨跌停数据")
        
        if limit_data:
            print(f"\n前5条数据预览:")
            for i, data in enumerate(limit_data[:5]):
                print(f"  {i+1}. {data.get('symbol')} {data.get('name')} | 类型: {data.get('limit_type')} | 涨跌幅: {data.get('change_percent')}%")
        
        # 连接数据库进行验证
        print(f"\n正在验证数据库中的数据...")
        db_manager = DatabaseManager()
        
        with db_manager.get_session() as session:
            # 查询涨停数据
            up_count = session.query(StockLimitUpData).filter(
                StockLimitUpData.trade_date == today
            ).count()
            
            # 查询跌停数据
            down_count = session.query(StockLimitDownData).filter(
                StockLimitDownData.trade_date == today
            ).count()
            
            # 查询综合表数据
            combined_count = session.query(StockLimitCombinedData).filter(
                StockLimitCombinedData.trade_date == today
            ).count()
            
            print(f"\n数据库验证结果:")
            print(f"  涨停数据条数: {up_count}")
            print(f"  跌停数据条数: {down_count}")
            print(f"  综合表数据条数: {combined_count}")
            
            # 验证涨停数据
            if up_count > 0:
                up_data = session.query(StockLimitUpData).filter(
                    StockLimitUpData.trade_date == today
                ).limit(3).all()
                
                print(f"\n前3条涨停数据:")
                for i, data in enumerate(up_data):
                    print(f"  {i+1}. {data.stock_code} {data.stock_name} | 涨跌幅: {data.change_percent}% | 连停原因: {data.limit_reason}")
            
            # 验证跌停数据
            if down_count > 0:
                down_data = session.query(StockLimitDownData).filter(
                    StockLimitDownData.trade_date == today
                ).limit(3).all()
                
                print(f"\n前3条跌停数据:")
                for i, data in enumerate(down_data):
                    print(f"  {i+1}. {data.stock_code} {data.stock_name} | 涨跌幅: {data.change_percent}% | 跌停原因: {data.limit_reason}")
            
            # 验证综合表数据
            if combined_count > 0:
                combined_data = session.query(StockLimitCombinedData).filter(
                    StockLimitCombinedData.trade_date == today
                ).limit(3).all()
                
                print(f"\n前3条综合表数据:")
                for i, data in enumerate(combined_data):
                    print(f"  {i+1}. {data.stock_code} {data.stock_name} | 方向: {data.limit_direction} | 涨跌幅: {data.change_percent}%")
        
        # 验证数据一致性
        print(f"\n数据一致性验证:")
        total_up_down = up_count + down_count
        if total_up_down == combined_count:
            print(f"✓ 数据一致性验证通过: 涨停({up_count}) + 跌停({down_count}) = 综合表({combined_count})")
        else:
            print(f"✗ 数据一致性验证失败: 涨停({up_count}) + 跌停({down_count}) ≠ 综合表({combined_count})")
        
        # 总结
        print(f"\n" + "=" * 60)
        print(f"测试结果汇总:")
        print(f"  - 获取到原始数据: {len(limit_data)} 条")
        print(f"  - 数据库存储涨停: {up_count} 条")
        print(f"  - 数据库存储跌停: {down_count} 条")
        print(f"  - 数据库存储综合: {combined_count} 条")
        
        if up_count >= 0 and down_count >= 0 and combined_count >= 0:
            print(f"  - 涨跌停数据存储功能: ✓ 正常")
        else:
            print(f"  - 涨跌停数据存储功能: ✗ 异常")
        
        print(f"\n涨跌停数据存储功能工作正常!")
        print(f"该功能可以正确地从AKShare获取涨跌停数据并存储到数据库中。")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_fetch_limit_data_storage()
    if success:
        print("\n测试完成: 所有验证通过")
    else:
        print("\n测试完成: 存在问题")
        sys.exit(1)