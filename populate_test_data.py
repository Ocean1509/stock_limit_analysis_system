#!/usr/bin/env python3
"""
填充测试数据脚本
用于生成资金流向分析服务的测试数据
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from datetime import datetime, timedelta
from decimal import Decimal
from src.database.db_connection import DatabaseManager
from src.database.fund_flow_models import FundFlowAnalysisResult

def populate_analysis_test_data():
    """填充资金流向分析测试数据"""
    print("=" * 50)
    print("填充资金流向分析测试数据")
    print("=" * 50)
    
    db_manager = DatabaseManager()
    
    with db_manager.get_session() as session:
        # 创建一些测试分析数据
        test_data = [
            {
                'analysis_date': datetime.now().date(),
                'stock_code': '000001',
                'stock_name': '平安银行',
                'limit_direction': 'UP',
                'main_net_inflow': Decimal('1500.25'),
                'small_net_inflow': Decimal('300.50'),
                'total_net_inflow': Decimal('1800.75'),
                'inflow_ratio': Decimal('0.0185'),
                'inflow_strength_score': Decimal('88.5'),
                'composite_score': Decimal('86.2'),
                'risk_level': 'LOW',
                'investment_suggestion': 'BUY'
            },
            {
                'analysis_date': datetime.now().date(),
                'stock_code': '600036',
                'stock_name': '招商银行', 
                'limit_direction': 'UP',
                'main_net_inflow': Decimal('2000.80'),
                'small_net_inflow': Decimal('400.20'),
                'total_net_inflow': Decimal('2401.00'),
                'inflow_ratio': Decimal('0.0220'),
                'inflow_strength_score': Decimal('92.3'),
                'composite_score': Decimal('89.7'),
                'risk_level': 'LOW',
                'investment_suggestion': 'STRONG_BUY'
            },
            {
                'analysis_date': (datetime.now() - timedelta(days=1)).date(),
                'stock_code': '000001',
                'stock_name': '平安银行',
                'limit_direction': 'UP',
                'main_net_inflow': Decimal('1200.60'),
                'small_net_inflow': Decimal('250.40'),
                'total_net_inflow': Decimal('1451.00'),
                'inflow_ratio': Decimal('0.0150'),
                'inflow_strength_score': Decimal('82.1'),
                'composite_score': Decimal('80.5'),
                'risk_level': 'MEDIUM',
                'investment_suggestion': 'BUY'
            }
        ]
        
        # 插入测试数据
        for data in test_data:
            # 检查是否已存在
            existing = session.query(FundFlowAnalysisResult).filter(
                FundFlowAnalysisResult.analysis_date == data['analysis_date'],
                FundFlowAnalysisResult.stock_code == data['stock_code']
            ).first()
            
            if not existing:
                analysis_result = FundFlowAnalysisResult(**data)
                session.add(analysis_result)
                print(f"添加测试数据: {data['stock_code']} - {data['stock_name']}")
        
        session.commit()
        print("测试数据填充完成!")
        
        # 验证数据插入
        count = session.query(FundFlowAnalysisResult).count()
        print(f"资金流向分析表现在有 {count} 条记录")

if __name__ == "__main__":
    try:
        populate_analysis_test_data()
    except Exception as e:
        print(f"填充测试数据失败: {e}")
        import traceback
        traceback.print_exc()