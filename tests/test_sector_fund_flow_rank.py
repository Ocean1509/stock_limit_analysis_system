#!/usr/bin/env python3
"""
板块资金流排名数据测试用例
用于测试行业、概念、地域板块的资金流数据获取和存储功能
"""

import sys
import os
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime
from src.database.db_connection import DatabaseManager
from src.services.fund_flow_service import FundFlowService
from src.database.models import IndustryFundFlowRank, ConceptFundFlowRank, RegionFundFlowRank


def test_sector_fund_flow_rank():
    """
    测试板块资金流排名数据功能
    包括：行业资金流、概念资金流、地域资金流
    """
    print("=" * 70)
    print("板块资金流排名数据功能测试")
    print("=" * 70)
    
    # 初始化数据库连接
    db_manager = DatabaseManager()
    
    with db_manager.get_session() as session:
        # 创建服务实例
        service = FundFlowService(session)
        test_date = datetime.now()
        
        print(f"测试日期: {test_date.date()}")
        print()
        
        # 1. 测试行业板块资金流数据
        print("1. 测试行业板块资金流数据获取和存储...")
        try:
            industry_result = service.sync_industry_fund_flow_rank(test_date)
            print(f"   ✓ 行业板块数据同步: {'成功' if industry_result else '失败'}")
            
            # 验证数据库中的行业板块数据
            industry_count = session.query(IndustryFundFlowRank).count()
            print(f"   ✓ 数据库中行业板块数据条数: {industry_count}")
            
            if industry_count > 0:
                sample_industry = session.query(IndustryFundFlowRank).limit(3).all()
                print("   ✓ 行业板块数据示例:")
                for item in sample_industry:
                    print(f"     - {item.sector_name}: 涨跌幅 {item.change_percent}%, "
                          f"股票数量 {item.stock_count}, 净流入 {item.net_inflow}")
        except Exception as e:
            print(f"   ✗ 行业板块数据测试失败: {str(e)}")
        
        print()
        
        # 2. 测试概念板块资金流数据
        print("2. 测试概念板块资金流数据获取和存储...")
        try:
            concept_result = service.sync_concept_fund_flow_rank(test_date)
            print(f"   ✓ 概念板块数据同步: {'成功' if concept_result else '失败'}")
            
            # 验证数据库中的概念板块数据
            concept_count = session.query(ConceptFundFlowRank).count()
            print(f"   ✓ 数据库中概念板块数据条数: {concept_count}")
            
            if concept_count > 0:
                sample_concept = session.query(ConceptFundFlowRank).limit(3).all()
                print("   ✓ 概念板块数据示例:")
                for item in sample_concept:
                    print(f"     - {item.sector_name}: 涨跌幅 {item.change_percent}%, "
                          f"股票数量 {item.stock_count}, 净流入 {item.net_inflow}")
        except Exception as e:
            print(f"   ✗ 概念板块数据测试失败: {str(e)}")
        
        print()
        
        # 3. 测试地域板块资金流数据
        print("3. 测试地域板块资金流数据获取和存储...")
        try:
            region_result = service.sync_region_fund_flow_rank(test_date)
            print(f"   ✓ 地域板块数据同步: {'成功' if region_result else '失败'}")
            
            # 验证数据库中的地域板块数据
            region_count = session.query(RegionFundFlowRank).count()
            print(f"   ✓ 数据库中地域板块数据条数: {region_count}")
            
            if region_count > 0:
                sample_region = session.query(RegionFundFlowRank).limit(3).all()
                print("   ✓ 地域板块数据示例:")
                for item in sample_region:
                    print(f"     - {item.region_name}: 涨跌幅 {item.change_percent}%, "
                          f"股票数量 {item.stock_count}, 净流入 {item.net_inflow}")
        except Exception as e:
            print(f"   ✗ 地域板块数据测试失败: {str(e)}")
        
        print()
        
        # 4. 测试全部同步功能
        print("4. 测试全部板块资金流数据同步...")
        try:
            all_results = service.sync_all_fund_flow_rank(test_date)
            print("   ✓ 全部板块数据同步结果:")
            for fund_type, result in all_results.items():
                print(f"     - {fund_type}: {'成功' if result else '失败'}")
        except Exception as e:
            print(f"   ✗ 全部板块数据同步失败: {str(e)}")
        
        print()
        
        # 5. 最终数据统计
        print("5. 最终数据统计:")
        final_industry_count = session.query(IndustryFundFlowRank).count()
        final_concept_count = session.query(ConceptFundFlowRank).count()
        final_region_count = session.query(RegionFundFlowRank).count()
        
        print(f"   - 行业板块数据: {final_industry_count} 条")
        print(f"   - 概念板块数据: {final_concept_count} 条")
        print(f"   - 地域板块数据: {final_region_count} 条")
        print(f"   - 总计: {final_industry_count + final_concept_count + final_region_count} 条")
    
    print()
    print("=" * 70)
    print("测试完成!")
    print("说明:")
    print("- 该测试会获取行业、概念、地域三大类板块的资金流排名数据")
    print("- 并将数据存储到对应的数据库表中")
    print("- 表结构与API返回的数据结构保持一致")
    print("=" * 70)


if __name__ == "__main__":
    test_sector_fund_flow_rank()