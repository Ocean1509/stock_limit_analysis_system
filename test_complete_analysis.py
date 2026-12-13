#!/usr/bin/env python3
"""
完整的资金流向分析服务测试
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from datetime import datetime, timedelta
from src.database.db_connection import DatabaseManager
from src.services.fund_flow_analysis_service import FundFlowAnalysisService
from src.database.fund_flow_models import FundFlowAnalysisResult

def test_complete_analysis():
    """完整的资金流向分析测试"""
    print("=" * 60)
    print("完整的资金流向分析服务测试")
    print("=" * 60)
    
    db_manager = DatabaseManager()
    
    with db_manager.get_session() as session:
        service = FundFlowAnalysisService(session)
        
        print("1. 测试分析结果查询功能...")
        today = datetime.now()
        
        # 查询今日分析结果
        results = service.get_analysis_results(today)
        print(f"   今日分析结果: {len(results)} 条记录")
        
        if results:
            for result in results[:2]:  # 显示前2条记录
                print(f"   - {result['stock_code']} {result['stock_name']}:")
                print(f"     评分: {result['composite_score']}, 建议: {result['investment_suggestion']}")
                print(f"     主力净流入: {result['main_net_inflow']} 万元")
        
        # 查询特定股票
        specific_results = service.get_analysis_results(today, '000001')
        print(f"   平安银行分析结果: {len(specific_results)} 条记录")
        
        print("2. 测试多日期查询...")
        yesterday = datetime.now() - timedelta(days=1)
        yesterday_results = service.get_analysis_results(yesterday)
        print(f"   昨日分析结果: {len(yesterday_results)} 条记录")
        
        print("3. 测试数据分析质量...")
        if results:
            # 检查数据完整性
            first_result = results[0]
            required_fields = ['stock_code', 'stock_name', 'composite_score', 
                             'main_net_inflow', 'investment_suggestion']
            
            missing_fields = []
            for field in required_fields:
                if field not in first_result or first_result[field] is None:
                    missing_fields.append(field)
            
            if missing_fields:
                print(f"   ⚠ 缺失字段: {missing_fields}")
            else:
                print("   ✓ 数据完整性检查通过")
                
            # 检查评分范围
            if 0 <= first_result['composite_score'] <= 100:
                print("   ✓ 评分范围检查通过")
            else:
                print(f"   ⚠ 评分范围异常: {first_result['composite_score']}")
        
        print("4. 测试服务方法...")
        # 测试_get_daily_limit_stocks方法（即使没有数据也要测试接口）
        try:
            limit_stocks = service._get_daily_limit_stocks(today)
            print(f"   涨跌停股票获取接口测试通过")
        except Exception as e:
            print(f"   ⚠ 涨跌停股票获取接口异常: {e}")
        
        print("5. 数据库状态检查...")
        total_records = session.query(FundFlowAnalysisResult).count()
        print(f"   资金流向分析表总记录数: {total_records}")
        
        distinct_stocks = session.query(FundFlowAnalysisResult.stock_code).distinct().count()
        print(f"   分析过的唯一股票数量: {distinct_stocks}")
        
        distinct_dates = session.query(FundFlowAnalysisResult.analysis_date).distinct().count()
        print(f"   分析覆盖的日期数量: {distinct_dates}")
    
    print("=" * 60)
    print("测试完成!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    try:
        test_complete_analysis()
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()