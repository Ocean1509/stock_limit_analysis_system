#!/usr/bin/env python3
"""
测试板块资金流数据采集和存储功能
"""

import asyncio
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.database.db_connection import DatabaseManager
from src.data_collection.fund_flow_collector import FundFlowCollector
from src.services.fund_flow_service import FundFlowService
from src.database.models import (
    IndustryFundFlowRank, ConceptFundFlowRank, RegionFundFlowRank
)


def test_fund_flow_collection():
    """测试板块资金流数据采集"""
    print("=" * 60)
    print("测试板块资金流数据采集功能")
    print("=" * 60)
    
    # 初始化数据库连接
    db_manager = DatabaseManager()
    
    with db_manager.get_session() as session:
        # 创建服务实例
        service = FundFlowService(session)
        
        # 测试日期（使用今天）
        test_date = datetime.now()
        print(f"测试日期: {test_date.date()}")
        
        # 测试行业板块资金流数据采集和存储
        print("\n1. 测试行业板块资金流数据采集和存储...")
        try:
            industry_success = service.sync_industry_fund_flow_rank(test_date)
            print(f"   行业板块资金流同步结果: {'✓ 成功' if industry_success else '✗ 失败'}")
        except Exception as e:
            print(f"   行业板块资金流同步异常: {str(e)}")
        
        # 测试概念板块资金流数据采集和存储
        print("\n2. 测试概念板块资金流数据采集和存储...")
        try:
            concept_success = service.sync_concept_fund_flow_rank(test_date)
            print(f"   概念板块资金流同步结果: {'✓ 成功' if concept_success else '✗ 失败'}")
        except Exception as e:
            print(f"   概念板块资金流同步异常: {str(e)}")
        
        # 测试地域板块资金流数据采集和存储
        print("\n3. 测试地域板块资金流数据采集和存储...")
        try:
            region_success = service.sync_region_fund_flow_rank(test_date)
            print(f"   地域板块资金流同步结果: {'✓ 成功' if region_success else '✗ 失败'}")
        except Exception as e:
            print(f"   地域板块资金流同步异常: {str(e)}")
        
        # 测试全部同步
        print("\n4. 测试全部板块资金流数据同步...")
        try:
            all_results = service.sync_all_fund_flow_rank(test_date)
            print(f"   全部同步结果:")
            for fund_type, result in all_results.items():
                print(f"     {fund_type}: {'✓ 成功' if result else '✗ 失败'}")
        except Exception as e:
            print(f"   全部同步异常: {str(e)}")
        
        # 验证数据库中的数据
        print("\n5. 验证数据库中的数据...")
        try:
            # 查询行业板块资金流数据
            industry_count = session.query(IndustryFundFlowRank).count()
            print(f"   行业板块资金流表记录数: {industry_count}")
            
            # 查询概念板块资金流数据
            concept_count = session.query(ConceptFundFlowRank).count()
            print(f"   概念板块资金流表记录数: {concept_count}")
            
            # 查询地域板块资金流数据
            region_count = session.query(RegionFundFlowRank).count()
            print(f"   地域板块资金流表记录数: {region_count}")
            
            # 显示一些示例数据
            if industry_count > 0:
                sample_industry = session.query(IndustryFundFlowRank).limit(3).all()
                print(f"\n   行业板块资金流示例数据:")
                for item in sample_industry:
                    print(f"     - {item.sector_name}: 净流入 {item.net_inflow}, 涨跌幅 {item.change_percent}%")
            
            if concept_count > 0:
                sample_concept = session.query(ConceptFundFlowRank).limit(3).all()
                print(f"\n   概念板块资金流示例数据:")
                for item in sample_concept:
                    print(f"     - {item.sector_name}: 净流入 {item.net_inflow}, 涨跌幅 {item.change_percent}%")
            
            if region_count > 0:
                sample_region = session.query(RegionFundFlowRank).limit(3).all()
                print(f"\n   地域板块资金流示例数据:")
                for item in sample_region:
                    print(f"     - {item.region_name}: 净流入 {item.net_inflow}, 涨跌幅 {item.change_percent}%")
                    
        except Exception as e:
            print(f"   数据验证异常: {str(e)}")
    
    print("\n" + "=" * 60)
    print("板块资金流数据采集测试完成")
    print("=" * 60)


if __name__ == "__main__":
    test_fund_flow_collection()