#!/usr/bin/env python3
"""
板块资金流服务
协调板块资金流数据的获取和存储
"""

from typing import List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
import logging

from ..data_collection.fund_flow_collector import FundFlowCollector
from ..database.stock_limit_service import StockLimitDataService
from ..core.exceptions import StockAnalysisException


class FundFlowService:
    """板块资金流服务类"""
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.collector = FundFlowCollector()
        self.data_service = StockLimitDataService(db_session)
        self.logger = logging.getLogger(__name__)
        
    def sync_industry_fund_flow_rank(self, date: datetime = None) -> bool:
        """
        同步行业板块资金流排名数据
        
        Args:
            date: 同步日期，默认为今天
            
        Returns:
            bool: 同步是否成功
        """
        try:
            if date is None:
                date = datetime.now()
                
            self.logger.info(f"开始同步行业板块数据，日期: {date.date()}")
            
            # 获取行业板块数据
            fund_flow_data = self.collector.fetch_industry_fund_flow_rank(date)
            
            if not fund_flow_data:
                self.logger.warning("未获取到行业板块数据")
                return False
            
            # 保存到数据库
            success = self.data_service.save_industry_fund_flow_rank(fund_flow_data)
            
            if success:
                self.logger.info(f"成功同步 {len(fund_flow_data)} 条行业板块数据")
            else:
                self.logger.error("保存行业板块数据失败")
                
            return success
            
        except Exception as e:
            self.logger.error(f"同步行业板块数据失败: {str(e)}")
            return False
    
    def sync_concept_fund_flow_rank(self, date: datetime = None) -> bool:
        """
        同步概念板块资金流排名数据
        
        Args:
            date: 同步日期，默认为今天
            
        Returns:
            bool: 同步是否成功
        """
        try:
            if date is None:
                date = datetime.now()
                
            self.logger.info(f"开始同步概念板块数据，日期: {date.date()}")
            
            # 获取概念板块数据
            fund_flow_data = self.collector.fetch_concept_fund_flow_rank(date)
            
            if not fund_flow_data:
                self.logger.warning("未获取到概念板块数据")
                return False
            
            # 保存到数据库
            success = self.data_service.save_concept_fund_flow_rank(fund_flow_data)
            
            if success:
                self.logger.info(f"成功同步 {len(fund_flow_data)} 条概念板块数据")
            else:
                self.logger.error("保存概念板块数据失败")
                
            return success
            
        except Exception as e:
            self.logger.error(f"同步概念板块数据失败: {str(e)}")
            return False
    
    def sync_region_fund_flow_rank(self, date: datetime = None) -> bool:
        """
        同步地域板块资金流排名数据
        
        Args:
            date: 同步日期，默认为今天
            
        Returns:
            bool: 同步是否成功
        """
        try:
            if date is None:
                date = datetime.now()
                
            self.logger.info(f"开始同步地域板块数据，日期: {date.date()}")
            
            # 获取地域板块数据
            fund_flow_data = self.collector.fetch_region_fund_flow_rank(date)
            
            if not fund_flow_data:
                self.logger.info("未获取到地域板块数据（可能是正常情况，因为地域板块数据可能不完整）")
                return True  # 返回True，因为这可能是预期的行为
            
            # 保存到数据库
            success = self.data_service.save_region_fund_flow_rank(fund_flow_data)
            
            if success:
                self.logger.info(f"成功同步 {len(fund_flow_data)} 条地域板块数据")
            else:
                self.logger.error("保存地域板块数据失败")
                
            return success
            
        except Exception as e:
            self.logger.error(f"同步地域板块数据失败: {str(e)}")
            return False
    
    def sync_all_fund_flow_rank(self, date: datetime = None) -> Dict[str, bool]:
        """
        同步所有板块资金流排名数据
        
        Args:
            date: 同步日期，默认为今天
            
        Returns:
            Dict[str, bool]: 各种类型数据同步结果
        """
        try:
            if date is None:
                date = datetime.now()
                
            self.logger.info(f"开始同步所有板块数据，日期: {date.date()}")
            
            results = {}
            
            # 同步行业板块
            results['industry'] = self.sync_industry_fund_flow_rank(date)
            
            # 同步概念板块
            results['concept'] = self.sync_concept_fund_flow_rank(date)
            
            # 同步地域板块
            results['region'] = self.sync_region_fund_flow_rank(date)
            
            success_count = sum(results.values())
            total_count = len(results)
            
            self.logger.info(f"完成所有板块数据同步，成功: {success_count}/{total_count}")
            
            return results
            
        except Exception as e:
            self.logger.error(f"同步所有板块数据失败: {str(e)}")
            return {'industry': False, 'concept': False, 'region': False}