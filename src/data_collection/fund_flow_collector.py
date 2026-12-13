"""
资金流向数据采集器
专门用于获取股票资金流向数据
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import akshare as ak
import pandas as pd
import logging

from .collector import DataCollector
from ..core.exceptions import DataCollectionError


class FundFlowCollector(DataCollector):
    """资金流向数据采集器"""
    
    def __init__(self):
        super().__init__("FundFlow Collector", "资金流向数据采集器")
        self.is_initialized = False
    
    def initialize(self) -> bool:
        """初始化采集器"""
        try:
            # 测试AKShare连接
            test_df = ak.stock_individual_fund_flow_em(symbol="000001", market="sz")
            self.is_initialized = not test_df.empty
            return self.is_initialized
        except Exception as e:
            self.logger.error(f"资金流向采集器初始化失败: {e}")
            return False
    
    def fetch_fund_flow(self, symbol: str, start_date: datetime, 
                       end_date: datetime) -> List[Dict[str, Any]]:
        """
        获取资金流向数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            List[Dict]: 资金流向数据列表
        """
        try:
            if not self.is_initialized:
                self.initialize()
            
            # 根据股票代码确定市场
            if symbol.startswith('60'):
                market = 'sh'
            elif symbol.startswith(('00', '30')):
                market = 'sz'
            elif symbol.startswith('8'):
                market = 'bj'
            else:
                market = 'sh'  # 默认为上海市场
            
            # 获取资金流向数据
            fund_flow_data = []
            
            # 使用AKShare获取资金流向
            try:
                df = ak.stock_individual_fund_flow_em(symbol=symbol, market=market)
                
                if not df.empty:
                    for _, row in df.iterrows():
                        # 解析日期
                        date_str = str(row.get('日期', datetime.now().strftime('%Y-%m-%d')))
                        try:
                            trade_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                        except:
                            trade_date = datetime.now().date()
                        
                        # 只返回指定日期范围内的数据
                        if start_date.date() <= trade_date <= end_date.date():
                            fund_flow_record = {
                                'symbol': symbol,
                                'trade_date': trade_date,
                                'main_net_inflow': self._safe_float(row, '主力净流入'),
                                'small_net_inflow': self._safe_float(row, '小单净流入'),
                                'big_net_inflow': self._safe_float(row, '大单净流入'),
                                'super_net_inflow': self._safe_float(row, '超大单净流入'),
                                'total_net_inflow': self._safe_float(row, '净流入'),
                                'main_inflow': self._safe_float(row, '主力流入'),
                                'main_outflow': self._safe_float(row, '主力流出'),
                                'big_inflow': self._safe_float(row, '大单流入'),
                                'big_outflow': self._safe_float(row, '大单流出'),
                                'middle_inflow': self._safe_float(row, '中单流入'),
                                'middle_outflow': self._safe_float(row, '中单流出'),
                                'small_inflow': self._safe_float(row, '小单流入'),
                                'small_outflow': self._safe_float(row, '小单流出')
                            }
                            fund_flow_data.append(fund_flow_record)
                
                self.logger.info(f"成功获取股票 {symbol} 的资金流向数据，共 {len(fund_flow_data)} 条记录")
                
            except Exception as e:
                self.logger.warning(f"使用AKShare获取资金流向失败: {e}")
                # 可以在这里添加备选数据源
            
            return fund_flow_data
            
        except Exception as e:
            self.logger.error(f"获取资金流向数据失败: {e}")
            raise DataCollectionError(f"获取资金流向数据失败: {str(e)}")
    
    def fetch_industry_fund_flow_rank(self, date: datetime) -> List[Dict[str, Any]]:
        """获取行业板块资金流排名"""
        try:
            date_str = date.strftime("%Y%m%d")
            
            # 使用AKShare获取行业资金流排名
            df = ak.stock_sector_fund_flow_rank(symbol="行业资金流", date=date_str)
            
            fund_flow_data = []
            if not df.empty:
                for _, row in df.iterrows():
                    fund_flow_record = {
                        'sector_name': str(row.get('行业名称', '')),
                        'net_inflow': self._safe_float(row, '净流入'),
                        'total_inflow': self._safe_float(row, '总流入'),
                        'total_outflow': self._safe_float(row, '总流出'),
                        'net_inflow_ratio': self._safe_float(row, '净流入率'),
                        'trade_date': date.date()
                    }
                    fund_flow_data.append(fund_flow_record)
            
            return fund_flow_data
            
        except Exception as e:
            self.logger.warning(f"获取行业资金流排名失败: {e}")
            return []
    
    def fetch_concept_fund_flow_rank(self, date: datetime) -> List[Dict[str, Any]]:
        """获取概念板块资金流排名"""
        try:
            date_str = date.strftime("%Y%m%d")
            
            # 使用AKShare获取概念资金流排名
            df = ak.stock_sector_fund_flow_rank(symbol="概念资金流", date=date_str)
            
            fund_flow_data = []
            if not df.empty:
                for _, row in df.iterrows():
                    fund_flow_record = {
                        'sector_name': str(row.get('概念名称', '')),
                        'net_inflow': self._safe_float(row, '净流入'),
                        'total_inflow': self._safe_float(row, '总流入'),
                        'total_outflow': self._safe_float(row, '总流出'),
                        'net_inflow_ratio': self._safe_float(row, '净流入率'),
                        'trade_date': date.date()
                    }
                    fund_flow_data.append(fund_flow_record)
            
            return fund_flow_data
            
        except Exception as e:
            self.logger.warning(f"获取概念资金流排名失败: {e}")
            return []
    
    def _safe_float(self, row, column_name, default=0.0):
        """安全地获取浮点数值"""
        try:
            value = row.get(column_name, default)
            if pd.isna(value) or value == '':
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def collect(self, *args, **kwargs) -> Any:
        """执行数据采集"""
        data_type = kwargs.get('data_type', 'fund_flow')
        
        if data_type == 'fund_flow':
            symbol = kwargs.get('symbol')
            start_date = kwargs.get('start_date')
            end_date = kwargs.get('end_date')
            if not all([symbol, start_date, end_date]):
                raise ValueError("采集资金流向数据需要提供symbol, start_date, end_date参数")
            return self.fetch_fund_flow(symbol, start_date, end_date)
        
        elif data_type == 'industry_rank':
            date = kwargs.get('date', datetime.now())
            return self.fetch_industry_fund_flow_rank(date)
        
        elif data_type == 'concept_rank':
            date = kwargs.get('date', datetime.now())
            return self.fetch_concept_fund_flow_rank(date)
        
        else:
            raise ValueError(f"不支持的数据类型: {data_type}")


# 全局采集器实例
fund_flow_collector = FundFlowCollector()


def get_fund_flow_collector() -> FundFlowCollector:
    """获取资金流向采集器实例"""
    return fund_flow_collector


if __name__ == "__main__":
    # 测试代码
    collector = FundFlowCollector()
    
    # 测试初始化
    if collector.initialize():
        print("资金流向采集器初始化成功")
        
        # 测试获取资金流向数据
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 1, 10)
        data = collector.fetch_fund_flow("000001", start_date, end_date)
        print(f"获取到 {len(data)} 条资金流向记录")
        
        # 测试获取行业排名
        industry_data = collector.fetch_industry_fund_flow_rank(datetime.now())
        print(f"获取到 {len(industry_data)} 条行业资金流记录")
        
    else:
        print("资金流向采集器初始化失败")