#!/usr/bin/env python3
"""
资金流向分析服务测试脚本
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from datetime import datetime
from src.database.db_connection import DatabaseManager
from src.services.fund_flow_analysis_service import FundFlowAnalysisService

def test_fund_flow_analysis():
    """测试资金流向分析服务"""
    print("=" * 50)
    print("资金流向分析服务测试")
    print("=" * 50)
    
    # 创建数据库管理器
    db_manager = DatabaseManager()
    
    # 测试数据库连接
    print("1. 测试数据库连接...")
    if not db_manager.test_connection():
        print("✗ 数据库连接失败")
        return False
    print("✓ 数据库连接成功")
    
    # 创建分析服务
    with db_manager.get_session() as session:
        service = FundFlowAnalysisService(session)
        
        print("2. 测试涨跌停股票获取...")
        today = datetime.now()
        limit_stocks = service._get_daily_limit_stocks(today)
        print(f"  找到 {len(limit_stocks)} 只涨跌停股票")
        
        if limit_stocks:
            print("3. 测试单只股票资金流向分析...")
            stock_data = limit_stocks[0]
            result = service._analyze_single_stock_fund_flow(stock_data, today)
            print(f"  股票 {stock_data['stock_code']} 分析完成")
            print(f"  资金流入强度评分: {result['inflow_strength_score']}")
            print(f"  综合评分: {result['composite_score']}")
            
            print("4. 测试分析结果保存...")
            success = service._save_analysis_results([result])
            if success:
                print("✓ 分析结果保存成功")
                
                print("5. 测试分析结果查询...")
                saved_results = service.get_analysis_results(today)
                print(f"  查询到 {len(saved_results)} 条分析记录")
            else:
                print("✗ 分析结果保存失败")
        else:
            print("⚠ 没有找到涨跌停股票数据，跳过详细测试")
    
    print("=" * 50)
    print("测试完成!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    try:
        test_fund_flow_analysis()
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()