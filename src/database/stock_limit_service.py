#!/usr/bin/env python3
"""
股票涨跌停数据服务
提供数据查询、存储等业务逻辑
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from decimal import Decimal
import logging

from .models import (
    StockLimitUpData, StockLimitDownData, StockLimitCombinedData,
    StockBasicInfo, StockLimitStatistics, ConceptPlateLimitStatistics,
    IndustrySectorData, ConceptSectorData,
    IndustryFundFlowRank, ConceptFundFlowRank, RegionFundFlowRank
)


class StockLimitDataService:
    """
    股票涨跌停数据服务类
    """
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)

    def save_limit_data_batch(self, limit_data_list: List[Dict[str, Any]], 
                             limit_direction: str = 'UP') -> bool:
        """
        批量保存涨跌停数据
        
        Args:
            limit_data_list: 涨跌停数据列表
            limit_direction: 涨跌方向，'UP'表示涨停，'DOWN'表示跌停
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if not limit_data_list:
                return True  # 如果没有数据，直接返回成功
            
            # 获取交易日期，用于清空当天数据
            trade_date = limit_data_list[0].get('date', datetime.now().date())
            if isinstance(trade_date, datetime):
                trade_date = trade_date.date()
            
            # 先清空当天的数据，避免重复
            if limit_direction == 'UP':
                self.db.query(StockLimitUpData).filter(
                    StockLimitUpData.trade_date == trade_date
                ).delete(synchronize_session=False)
            elif limit_direction == 'DOWN':
                self.db.query(StockLimitDownData).filter(
                    StockLimitDownData.trade_date == trade_date
                ).delete(synchronize_session=False)
            
            # 同样清空综合表中的当天数据
            self.db.query(StockLimitCombinedData).filter(
                StockLimitCombinedData.trade_date == trade_date,
                StockLimitCombinedData.limit_direction == limit_direction
            ).delete(synchronize_session=False)
            
            # 插入新数据
            for data in limit_data_list:
                # 统一存储到综合表
                combined_record = StockLimitCombinedData(
                    trade_date=data.get('date', datetime.now().date()),
                    stock_code=data.get('symbol'),
                    stock_name=data.get('name'),
                    pre_close_price=data.get('pre_close_price'),
                    close_price=data.get('close_price'),
                    change_percent=data.get('change_percent'),
                    turnover_amount=data.get('turnover'),
                    volume=data.get('volume'),
                    limit_direction=limit_direction,
                    limit_reason=data.get('reason'),
                    continuous_limit_days=data.get('zt_board_num', 1) if limit_direction == 'UP' else data.get('dt_board_num', 1),
                    first_limit_time=data.get('first_limit_time'),
                    last_limit_time=data.get('last_limit_time'),
                    open_times=data.get('open_times', 0),
                    limit_open_rate=data.get('limit_ratio'),
                    market_type=data.get('market_type'),
                    industry_plate=data.get('industry_plate'),
                    concept_plates=data.get('concept_plates'),
                    pe_ratio=data.get('pe_ratio'),
                    pb_ratio=data.get('pb_ratio'),
                    total_market_cap=data.get('total_market_cap'),
                    circulating_market_cap=data.get('circulating_market_cap')
                )
                
                self.db.add(combined_record)
                
                # 根据方向分别存储到对应表
                if limit_direction == 'UP':
                    up_record = StockLimitUpData(
                        trade_date=data.get('date', datetime.now().date()),
                        stock_code=data.get('symbol'),
                        stock_name=data.get('name'),
                        pre_close_price=data.get('pre_close_price'),
                        close_price=data.get('close_price'),
                        change_percent=data.get('change_percent'),
                        turnover_amount=data.get('turnover'),
                        volume=data.get('volume'),
                        limit_reason=data.get('reason'),
                        continuous_limit_days=data.get('zt_board_num', 1),
                        first_limit_time=data.get('first_limit_time'),
                        last_limit_time=data.get('last_limit_time'),
                        open_times=data.get('open_times', 0),
                        limit_open_rate=data.get('limit_ratio'),
                        market_type=data.get('market_type'),
                        industry_plate=data.get('industry_plate'),
                        concept_plates=data.get('concept_plates')
                    )
                    self.db.add(up_record)
                elif limit_direction == 'DOWN':
                    down_record = StockLimitDownData(
                        trade_date=data.get('date', datetime.now().date()),
                        stock_code=data.get('symbol'),
                        stock_name=data.get('name'),
                        pre_close_price=data.get('pre_close_price'),
                        close_price=data.get('close_price'),
                        change_percent=data.get('change_percent'),
                        turnover_amount=data.get('turnover'),
                        volume=data.get('volume'),
                        limit_reason=data.get('reason'),
                        continuous_limit_days=data.get('dt_board_num', 1),
                        first_limit_time=data.get('first_limit_time'),
                        last_limit_time=data.get('last_limit_time'),
                        open_times=data.get('open_times', 0),
                        market_type=data.get('market_type'),
                        industry_plate=data.get('industry_plate'),
                        concept_plates=data.get('concept_plates')
                    )
                    self.db.add(down_record)
            
            self.db.commit()
            self.logger.info(f"成功保存 {len(limit_data_list)} 条涨跌停数据")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"保存涨跌停数据失败: {str(e)}")
            return False

    def save_sector_data_batch(self, sector_data_list: List[Dict[str, Any]], 
                              sector_type: str = 'INDUSTRY') -> bool:
        """
        批量保存板块数据（如果有相同唯一键的数据则更新）
        
        Args:
            sector_data_list: 板块数据列表
            sector_type: 板块类型，'INDUSTRY'表示行业板块，'CONCEPT'表示概念板块
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if not sector_data_list:
                return True  # 如果没有数据，直接返回成功
            
            # 获取请求日期，用于处理数据
            request_date = sector_data_list[0].get('request_date', datetime.now().date())
            if isinstance(request_date, str):
                from datetime import datetime as dt_module
                if len(request_date) == 10:  # YYYY-MM-DD format
                    request_date = dt_module.strptime(request_date, '%Y-%m-%d').date()
                else:
                    request_date = dt_module.now().date()
            elif isinstance(request_date, datetime):
                request_date = request_date.date()
            
            # 不再清空当天数据，而是逐条处理（插入或更新）
            for data in sector_data_list:
                sector_name = data.get('sector_name', data.get('板块', ''))
                data_date = data.get('data_date', request_date)
                
                # 不再使用 sector_code 字段
                sector_code = None  # sector_code 字段已移除
                
                if sector_type == 'INDUSTRY':
                    # 先尝试查找是否存在相同唯一键的数据
                    existing_record = self.db.query(IndustrySectorData).filter(
                        IndustrySectorData.data_date == data_date,
                        IndustrySectorData.sector_name == sector_name
                    ).first()
                    
                    if existing_record:
                        # 如果存在，则更新数据
                        existing_record.leader_stock = data.get('leader_stock', data.get('领涨股', ''))
                        existing_record.cons_num = data.get('cons_num', data.get('成分股数量', 0))
                        existing_record.drive_event = data.get('drive_event', data.get('驱动事件', ''))
                        existing_record.data_date = data_date
                        # 注意：不要更新 created_at，只更新 updated_at
                    else:
                        # 如果不存在，则插入新数据
                        sector_record = IndustrySectorData(
                            sector_name=sector_name,
                            leader_stock=data.get('leader_stock', data.get('领涨股', '')),
                            cons_num=data.get('cons_num', data.get('成分股数量', 0)),
                            drive_event=data.get('drive_event', data.get('驱动事件', '')),
                            data_date=data_date
                        )
                        self.db.add(sector_record)
                elif sector_type == 'CONCEPT':
                    # 先尝试查找是否存在相同唯一键的数据
                    existing_record = self.db.query(ConceptSectorData).filter(
                        ConceptSectorData.data_date == data_date,
                        ConceptSectorData.sector_name == sector_name
                    ).first()
                    
                    if existing_record:
                        # 如果存在，则更新数据
                        existing_record.sector_name = sector_name
                        existing_record.leader_stock = data.get('leader_stock', data.get('领涨股', ''))
                        existing_record.cons_num = data.get('cons_num', data.get('成分股数量', 0))
                        existing_record.drive_event = data.get('drive_event', data.get('驱动事件', ''))
                        existing_record.data_date = data_date
                        # 注意：不要更新 created_at，只更新 updated_at
                    else:
                        # 如果不存在，则插入新数据
                        sector_record = ConceptSectorData(
                            sector_name=sector_name,
                            leader_stock=data.get('leader_stock', data.get('领涨股', '')),
                            cons_num=data.get('cons_num', data.get('成分股数量', 0)),
                            drive_event=data.get('drive_event', data.get('驱动事件', '')),
                            data_date=data_date
                        )
                        self.db.add(sector_record)
            
            self.db.commit()
            self.logger.info(f"成功处理 {len(sector_data_list)} 条{sector_type}板块数据（插入或更新）")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"处理{sector_type}板块数据失败: {str(e)}")
            return False

    def _safe_decimal(self, value):
        """安全转换为Decimal类型"""
        try:
            if value is None:
                return None
            if isinstance(value, (int, float, Decimal)):
                return Decimal(str(value))
            if isinstance(value, str):
                if value == '':
                    return None
                return Decimal(value)
            return Decimal(str(value))
        except:
            return None

    def get_limit_data_by_date(self, trade_date: date, 
                              limit_direction: str = 'UP') -> List[Dict[str, Any]]:
        """
        根据日期获取涨跌停数据
        
        Args:
            trade_date: 交易日期
            limit_direction: 涨跌方向，'UP'表示涨停，'DOWN'表示跌停
            
        Returns:
            List[Dict[str, Any]]: 涨跌停数据列表
        """
        try:
            if limit_direction == 'UP':
                query = self.db.query(StockLimitUpData).filter(
                    StockLimitUpData.trade_date == trade_date
                )
            elif limit_direction == 'DOWN':
                query = self.db.query(StockLimitDownData).filter(
                    StockLimitDownData.trade_date == trade_date
                )
            else:
                query = self.db.query(StockLimitCombinedData).filter(
                    StockLimitCombinedData.trade_date == trade_date
                )
            
            records = query.all()
            result = []
            
            for record in records:
                result.append({
                    'id': record.id,
                    'trade_date': record.trade_date,
                    'stock_code': record.stock_code,
                    'stock_name': record.stock_name,
                    'pre_close_price': float(record.pre_close_price) if record.pre_close_price else None,
                    'close_price': float(record.close_price) if record.close_price else None,
                    'change_percent': float(record.change_percent) if record.change_percent else None,
                    'turnover_amount': record.turnover_amount,
                    'volume': record.volume,
                    'limit_reason': record.limit_reason,
                    'continuous_limit_days': record.continuous_limit_days,
                    'first_limit_time': record.first_limit_time,
                    'last_limit_time': record.last_limit_time,
                    'open_times': record.open_times,
                    'limit_open_rate': float(record.limit_open_rate) if record.limit_open_rate else None,
                    'market_type': record.market_type,
                    'industry_plate': record.industry_plate,
                    'concept_plates': record.concept_plates,
                    'created_at': record.created_at
                })
            
            return result
            
        except Exception as e:
            self.logger.error(f"查询涨跌停数据失败: {str(e)}")
            return []

    def get_limit_data_by_stock(self, stock_code: str, 
                               start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        根据股票代码和日期范围获取涨跌停数据
        
        Args:
            stock_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            List[Dict[str, Any]]: 涨跌停数据列表
        """
        try:
            records = self.db.query(StockLimitCombinedData).filter(
                and_(
                    StockLimitCombinedData.stock_code == stock_code,
                    StockLimitCombinedData.trade_date >= start_date,
                    StockLimitCombinedData.trade_date <= end_date
                )
            ).order_by(StockLimitCombinedData.trade_date.desc()).all()
            
            result = []
            
            for record in records:
                result.append({
                    'id': record.id,
                    'trade_date': record.trade_date,
                    'stock_code': record.stock_code,
                    'stock_name': record.stock_name,
                    'pre_close_price': float(record.pre_close_price) if record.pre_close_price else None,
                    'close_price': float(record.close_price) if record.close_price else None,
                    'change_percent': float(record.change_percent) if record.change_percent else None,
                    'turnover_amount': record.turnover_amount,
                    'volume': record.volume,
                    'limit_direction': record.limit_direction,
                    'limit_reason': record.limit_reason,
                    'continuous_limit_days': record.continuous_limit_days,
                    'first_limit_time': record.first_limit_time,
                    'last_limit_time': record.last_limit_time,
                    'open_times': record.open_times,
                    'limit_open_rate': float(record.limit_open_rate) if record.limit_open_rate else None,
                    'market_type': record.market_type,
                    'industry_plate': record.industry_plate,
                    'concept_plates': record.concept_plates,
                    'pe_ratio': float(record.pe_ratio) if record.pe_ratio else None,
                    'pb_ratio': float(record.pb_ratio) if record.pb_ratio else None,
                    'total_market_cap': record.total_market_cap,
                    'circulating_market_cap': record.circulating_market_cap,
                    'created_at': record.created_at
                })
            
            return result
            
        except Exception as e:
            self.logger.error(f"查询股票涨跌停数据失败: {str(e)}")
            return []

    def get_limit_statistics_by_date(self, trade_date: date) -> Dict[str, Any]:
        """
        获取指定日期的涨跌停统计数据
        
        Args:
            trade_date: 交易日期
            
        Returns:
            Dict[str, Any]: 统计数据
        """
        try:
            # 统计涨停数据
            limit_up_count = self.db.query(StockLimitUpData).filter(
                StockLimitUpData.trade_date == trade_date
            ).count()
            
            # 统计跌停数据
            limit_down_count = self.db.query(StockLimitDownData).filter(
                StockLimitDownData.trade_date == trade_date
            ).count()
            
            # 按市场类型统计
            sh_up_count = self.db.query(StockLimitUpData).filter(
                and_(
                    StockLimitUpData.trade_date == trade_date,
                    StockLimitUpData.market_type == 'SH'
                )
            ).count()
            
            sz_up_count = self.db.query(StockLimitUpData).filter(
                and_(
                    StockLimitUpData.trade_date == trade_date,
                    StockLimitUpData.market_type == 'SZ'
                )
            ).count()
            
            bj_up_count = self.db.query(StockLimitUpData).filter(
                and_(
                    StockLimitUpData.trade_date == trade_date,
                    StockLimitUpData.market_type == 'BJ'
                )
            ).count()
            
            # 获取最大涨跌幅
            max_up_change = self.db.query(func.max(StockLimitUpData.change_percent)).filter(
                StockLimitUpData.trade_date == trade_date
            ).scalar()
            
            max_down_change = self.db.query(func.min(StockLimitDownData.change_percent)).filter(
                StockLimitDownData.trade_date == trade_date
            ).scalar()
            
            return {
                'total_limit_up_count': limit_up_count,
                'total_limit_down_count': limit_down_count,
                'sh_limit_up_count': sh_up_count,
                'sz_limit_up_count': sz_up_count,
                'bj_limit_up_count': bj_up_count,
                'highest_single_change': float(max_up_change) if max_up_change else 0,
                'lowest_single_change': float(max_down_change) if max_down_change else 0
            }
            
        except Exception as e:
            self.logger.error(f"查询涨跌停统计数据失败: {str(e)}")
            return {}

    def save_stock_basic_info(self, stock_info: Dict[str, Any]) -> bool:
        """
        保存股票基本信息
        
        Args:
            stock_info: 股票信息字典
            
        Returns:
            bool: 保存是否成功
        """
        try:
            # 检查是否已存在该股票信息
            existing_stock = self.db.query(StockBasicInfo).filter(
                StockBasicInfo.stock_code == stock_info.get('stock_code')
            ).first()
            
            if existing_stock:
                # 更新现有记录
                for key, value in stock_info.items():
                    if hasattr(existing_stock, key):
                        setattr(existing_stock, key, value)
                existing_stock.updated_at = func.current_timestamp()
            else:
                # 创建新记录
                stock_record = StockBasicInfo(**stock_info)
                self.db.add(stock_record)
            
            self.db.commit()
            self.logger.info(f"成功保存股票基本信息: {stock_info.get('stock_code')}")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"保存股票基本信息失败: {str(e)}")
            return False

    def get_stock_basic_info(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """
        获取股票基本信息
        
        Args:
            stock_code: 股票代码
            
        Returns:
            Optional[Dict[str, Any]]: 股票基本信息
        """
        try:
            record = self.db.query(StockBasicInfo).filter(
                StockBasicInfo.stock_code == stock_code
            ).first()
            
            if record:
                return {
                    'id': record.id,
                    'stock_code': record.stock_code,
                    'stock_name': record.stock_name,
                    'market_type': record.market_type,
                    'industry_plate': record.industry_plate,
                    'concept_plates': record.concept_plates,
                    'listing_date': record.listing_date,
                    'total_shares': record.total_shares,
                    'circulating_shares': record.circulating_shares,
                    'pe_ttm': float(record.pe_ttm) if record.pe_ttm else None,
                    'pb_ratio': float(record.pb_ratio) if record.pb_ratio else None,
                    'status': record.status,
                    'created_at': record.created_at,
                    'updated_at': record.updated_at
                }
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"查询股票基本信息失败: {str(e)}")
            return None

    def get_industry_sector_data(self, request_date: date) -> List[Dict[str, Any]]:
        """
        获取行业板块数据
        
        Args:
            request_date: 请求日期
            
        Returns:
            List[Dict[str, Any]]: 行业板块数据列表
        """
        try:
            records = self.db.query(IndustrySectorData).filter(
                IndustrySectorData.data_date == request_date
            ).order_by(IndustrySectorData.cons_num.desc()).all()
            
            result = []
            for record in records:
                result.append({
                    'id': record.id,
                    'sector_name': record.sector_name,
                    'leader_stock': record.leader_stock,
                    'cons_num': record.cons_num,
                    'drive_event': record.drive_event,
                    'data_date': record.data_date,
                    'created_at': record.created_at,
                    'updated_at': record.updated_at
                })
            
            return result
            
        except Exception as e:
            self.logger.error(f"查询行业板块数据失败: {str(e)}")
            return []

    def get_concept_sector_data(self, request_date: date) -> List[Dict[str, Any]]:
        """
        获取概念板块数据
        
        Args:
            request_date: 请求日期
            
        Returns:
            List[Dict[str, Any]]: 概念板块数据列表
        """
        try:
            records = self.db.query(ConceptSectorData).filter(
                ConceptSectorData.data_date == request_date
            ).order_by(ConceptSectorData.cons_num.desc()).all()
            
            result = []
            for record in records:
                result.append({
                    'id': record.id,
                    'sector_name': record.sector_name,
                    'leader_stock': record.leader_stock,
                    'cons_num': record.cons_num,
                    'drive_event': record.drive_event,
                    'data_date': record.data_date,
                    'created_at': record.created_at,
                    'updated_at': record.updated_at
                })
            
            return result
            
        except Exception as e:
            self.logger.error(f"查询概念板块数据失败: {str(e)}")
            return []

    def save_industry_fund_flow_rank(self, fund_flow_data_list: List[Dict[str, Any]]) -> bool:
        """
        保存行业板块资金流排名数据
        
        Args:
            fund_flow_data_list: 行业板块资金流数据列表
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if not fund_flow_data_list:
                return True  # 如果没有数据，直接返回成功
            
            # 获取数据日期，用于清空当天数据
            data_date = fund_flow_data_list[0].get('data_date', datetime.now().date())
            if isinstance(data_date, str):
                from datetime import datetime as dt_module
                if len(data_date) == 10:  # YYYY-MM-DD format
                    data_date = dt_module.strptime(data_date, '%Y-%m-%d').date()
                else:
                    data_date = dt_module.now().date()
            elif isinstance(data_date, datetime):
                data_date = data_date.date()
            
            # 先清空当天的数据，避免重复
            self.db.query(IndustryFundFlowRank).filter(
                IndustryFundFlowRank.data_date == data_date
            ).delete(synchronize_session=False)
            
            # 插入新数据
            for data in fund_flow_data_list:
                fund_flow_record = IndustryFundFlowRank(
                    sector_name=data.get('sector_name', data.get('行业板块名称', '')),
                    change_percent=self._safe_decimal(data.get('change_percent', data.get('涨跌幅', 0))),
                    net_inflow=int(data.get('net_inflow', data.get('净流入', 0))) if data.get('net_inflow', data.get('净流入', 0)) is not None else 0,
                    total_inflow=int(data.get('total_inflow', data.get('总流入', 0))) if data.get('total_inflow', data.get('总流入', 0)) is not None else 0,
                    total_outflow=int(data.get('total_outflow', data.get('总流出', 0))) if data.get('total_outflow', data.get('总流出', 0)) is not None else 0,
                    lead_stock=data.get('lead_stock', data.get('领涨股票代码', '')),
                    lead_stock_name=data.get('lead_stock_name', data.get('领涨股票名称', '')),
                    stock_count=int(data.get('stock_count', data.get('成分股数量', 0))) if data.get('stock_count', data.get('成分股数量', 0)) is not None else 0,
                    avg_change=self._safe_decimal(data.get('avg_change', data.get('平均涨跌幅', 0))),
                    data_date=data_date
                )
                
                self.db.add(fund_flow_record)
            
            self.db.commit()
            self.logger.info(f"成功保存 {len(fund_flow_data_list)} 条行业板块资金流数据")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"保存行业板块资金流数据失败: {str(e)}")
            return False

    def save_concept_fund_flow_rank(self, fund_flow_data_list: List[Dict[str, Any]]) -> bool:
        """
        保存概念板块资金流排名数据
        
        Args:
            fund_flow_data_list: 概念板块资金流数据列表
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if not fund_flow_data_list:
                return True  # 如果没有数据，直接返回成功
            
            # 获取数据日期，用于清空当天数据
            data_date = fund_flow_data_list[0].get('data_date', datetime.now().date())
            if isinstance(data_date, str):
                from datetime import datetime as dt_module
                if len(data_date) == 10:  # YYYY-MM-DD format
                    data_date = dt_module.strptime(data_date, '%Y-%m-%d').date()
                else:
                    data_date = dt_module.now().date()
            elif isinstance(data_date, datetime):
                data_date = data_date.date()
            
            # 先清空当天的数据，避免重复
            self.db.query(ConceptFundFlowRank).filter(
                ConceptFundFlowRank.data_date == data_date
            ).delete(synchronize_session=False)
            
            # 插入新数据
            for data in fund_flow_data_list:
                fund_flow_record = ConceptFundFlowRank(
                    sector_name=data.get('sector_name', data.get('概念板块名称', '')),
                    change_percent=self._safe_decimal(data.get('change_percent', data.get('涨跌幅', 0))),
                    net_inflow=int(data.get('net_inflow', data.get('净流入', 0))) if data.get('net_inflow', data.get('净流入', 0)) is not None else 0,
                    total_inflow=int(data.get('total_inflow', data.get('总流入', 0))) if data.get('total_inflow', data.get('总流入', 0)) is not None else 0,
                    total_outflow=int(data.get('total_outflow', data.get('总流出', 0))) if data.get('total_outflow', data.get('总流出', 0)) is not None else 0,
                    lead_stock=data.get('lead_stock', data.get('领涨股票代码', '')),
                    lead_stock_name=data.get('lead_stock_name', data.get('领涨股票名称', '')),
                    stock_count=int(data.get('stock_count', data.get('成分股数量', 0))) if data.get('stock_count', data.get('成分股数量', 0)) is not None else 0,
                    avg_change=self._safe_decimal(data.get('avg_change', data.get('平均涨跌幅', 0))),
                    data_date=data_date
                )
                
                self.db.add(fund_flow_record)
            
            self.db.commit()
            self.logger.info(f"成功保存 {len(fund_flow_data_list)} 条概念板块资金流数据")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"保存概念板块资金流数据失败: {str(e)}")
            return False

    def save_region_fund_flow_rank(self, fund_flow_data_list: List[Dict[str, Any]]) -> bool:
        """
        保存地域板块资金流排名数据
        
        Args:
            fund_flow_data_list: 地域板块资金流数据列表
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if not fund_flow_data_list:
                return True  # 如果没有数据，直接返回成功
            
            # 获取数据日期，用于清空当天数据
            data_date = fund_flow_data_list[0].get('data_date', datetime.now().date())
            if isinstance(data_date, str):
                from datetime import datetime as dt_module
                if len(data_date) == 10:  # YYYY-MM-DD format
                    data_date = dt_module.strptime(data_date, '%Y-%m-%d').date()
                else:
                    data_date = dt_module.now().date()
            elif isinstance(data_date, datetime):
                data_date = data_date.date()
            
            # 先清空当天的数据，避免重复
            self.db.query(RegionFundFlowRank).filter(
                RegionFundFlowRank.data_date == data_date
            ).delete(synchronize_session=False)
            
            # 插入新数据
            for data in fund_flow_data_list:
                fund_flow_record = RegionFundFlowRank(
                    region_name=data.get('region_name', data.get('地域名称', '')),
                    change_percent=self._safe_decimal(data.get('change_percent', data.get('涨跌幅', 0))),
                    net_inflow=int(data.get('net_inflow', data.get('净流入', 0))) if data.get('net_inflow', data.get('净流入', 0)) is not None else 0,
                    total_inflow=int(data.get('total_inflow', data.get('总流入', 0))) if data.get('total_inflow', data.get('总流入', 0)) is not None else 0,
                    total_outflow=int(data.get('total_outflow', data.get('总流出', 0))) if data.get('total_outflow', data.get('总流出', 0)) is not None else 0,
                    lead_stock=data.get('lead_stock', data.get('领涨股票代码', '')),
                    lead_stock_name=data.get('lead_stock_name', data.get('领涨股票名称', '')),
                    stock_count=int(data.get('stock_count', data.get('成分股数量', 0))) if data.get('stock_count', data.get('成分股数量', 0)) is not None else 0,
                    avg_change=self._safe_decimal(data.get('avg_change', data.get('平均涨跌幅', 0))),
                    data_date=data_date
                )
                
                self.db.add(fund_flow_record)
            
            self.db.commit()
            self.logger.info(f"成功保存 {len(fund_flow_data_list)} 条地域板块资金流数据")
            return True
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"保存地域板块资金流数据失败: {str(e)}")
            return False