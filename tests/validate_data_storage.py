#!/usr/bin/env python3
"""
验证涨停跌停数据是否正确存储到数据库
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db_connection import DatabaseManager
from src.database.models import StockLimitUpData, StockLimitDownData, StockLimitCombinedData
from sqlalchemy import func


def validate_data_storage():
    """
    验证数据存储功能
    """
    print("=" * 60)
    print("数据存储验证")
    print(f"验证时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    db_manager = DatabaseManager()
    
    with db_manager.get_session() as session:
        # 获取各表的统计数据
        total_up = session.query(StockLimitUpData).count()
        total_down = session.query(StockLimitDownData).count()
        total_combined = session.query(StockLimitCombinedData).count()
        
        print(f"涨停表总记录数: {total_up}")
        print(f"跌停表总记录数: {total_down}")
        print(f"综合表总记录数: {total_combined}")
        
        # 获取最新的数据日期
        latest_up_date = session.query(func.max(StockLimitUpData.trade_date)).scalar()
        latest_down_date = session.query(func.max(StockLimitDownData.trade_date)).scalar()
        latest_combined_date = session.query(func.max(StockLimitCombinedData.trade_date)).scalar()
        
        print(f"\n涨停表最新数据日期: {latest_up_date}")
        print(f"跌停表最新数据日期: {latest_down_date}")
        print(f"综合表最新数据日期: {latest_combined_date}")
        
        # 验证最新日期的数据
        if latest_up_date:
            up_count_today = session.query(StockLimitUpData).filter(
                StockLimitUpData.trade_date == latest_up_date
            ).count()
            print(f"\n最新日期涨停数据条数: {up_count_today}")
            
            # 显示部分涨停数据样本
            up_samples = session.query(StockLimitUpData).filter(
                StockLimitUpData.trade_date == latest_up_date
            ).limit(3).all()
            
            if up_samples:
                print("涨停数据样本:")
                for i, sample in enumerate(up_samples):
                    print(f"  {i+1}. {sample.stock_code} {sample.stock_name} | 涨跌幅: {float(sample.change_percent or 0):.2f}% | 市场: {sample.market_type}")
        
        if latest_down_date:
            down_count_today = session.query(StockLimitDownData).filter(
                StockLimitDownData.trade_date == latest_down_date
            ).count()
            print(f"\n最新日期跌停数据条数: {down_count_today}")
            
            # 显示部分跌停数据样本
            down_samples = session.query(StockLimitDownData).filter(
                StockLimitDownData.trade_date == latest_down_date
            ).limit(3).all()
            
            if down_samples:
                print("跌停数据样本:")
                for i, sample in enumerate(down_samples):
                    print(f"  {i+1}. {sample.stock_code} {sample.stock_name} | 涨跌幅: {float(sample.change_percent or 0):.2f}% | 市场: {sample.market_type}")
        
        if latest_combined_date:
            combined_count_today = session.query(StockLimitCombinedData).filter(
                StockLimitCombinedData.trade_date == latest_combined_date
            ).count()
            print(f"\n最新日期综合表数据条数: {combined_count_today}")
            
            # 显示部分综合表数据样本
            combined_samples = session.query(StockLimitCombinedData).filter(
                StockLimitCombinedData.trade_date == latest_combined_date
            ).limit(3).all()
            
            if combined_samples:
                print("综合表数据样本:")
                for i, sample in enumerate(combined_samples):
                    print(f"  {i+1}. {sample.stock_code} {sample.stock_name} | 方向: {sample.limit_direction} | 涨跌幅: {float(sample.change_percent or 0):.2f}% | 市场: {sample.market_type}")
        
        # 验证数据一致性
        print(f"\n数据一致性验证:")
        if latest_up_date == latest_combined_date:
            up_today = session.query(StockLimitUpData).filter(StockLimitUpData.trade_date == latest_up_date).count()
            down_today = session.query(StockLimitDownData).filter(StockLimitDownData.trade_date == latest_down_date if latest_down_date else None).count() if latest_down_date else 0
            combined_today = session.query(StockLimitCombinedData).filter(StockLimitCombinedData.trade_date == latest_combined_date).count()
            
            expected_combined = up_today + down_today
            
            if expected_combined == combined_today:
                print(f"✓ 数据一致性验证通过: 涨停({up_today}) + 跌停({down_today}) = 综合表({combined_today})")
            else:
                print(f"⚠ 数据一致性验证: 涨停({up_today}) + 跌停({down_today}) = {expected_combined}, 综合表({combined_today})")
    
    print(f"\n" + "=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    validate_data_storage()