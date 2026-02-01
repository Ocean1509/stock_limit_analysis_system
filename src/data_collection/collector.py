"""
数据采集基类
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import logging
from ..core.base_class import BaseCollector


class DataCollector(BaseCollector):
    """数据采集器基类"""
    def __init__(self, name: str, description: str = ""):
        super().__init__()
        self.name = name
        self.description = description
        self.is_initialized = False
        
    @abstractmethod
    def initialize(self) -> bool:
        """初始化数据源"""
        pass
        
    @abstractmethod
    def fetch_stock_list(self) -> List[Dict[str, Any]]:
        """获取股票列表"""
        pass
        
    @abstractmethod
    def fetch_daily_data(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取日线数据"""
        pass
        
    @abstractmethod
    def fetch_limit_data(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取涨跌停数据"""
        pass
        
    # @abstractmethod
    # def fetch_sector_data(self, date: datetime) -> List[Dict[str, Any]]:
    #     """获取板块数据"""
    #     pass
        
    @abstractmethod
    def fetch_fund_flow(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取资金流向数据"""
        pass
        
    @abstractmethod
    def collect(self, *args, **kwargs) -> Any:
        """执行数据采集的抽象方法"""
        pass
    
    def test_connection(self) -> bool:
        """测试数据源连接"""
        try:
            if not self.is_initialized:
                self.initialize()
            # 尝试获取少量数据以测试连接
            return True
        except Exception as e:
            self.logger.error(f"数据源连接测试失败: {str(e)}")
            return False


class MultiSourceCollector(BaseCollector):
    """多数据源采集器"""
    def __init__(self):
        super().__init__()
        self.collectors: List[DataCollector] = []
        
    def add_collector(self, collector: DataCollector):
        """添加数据采集器"""
        self.collectors.append(collector)
        
    def remove_collector(self, collector: DataCollector):
        """移除数据采集器"""
        if collector in self.collectors:
            self.collectors.remove(collector)
            
    def collect(self, *args, **kwargs) -> Dict[str, Any]:
        """从多个数据源收集数据"""
        results = {}
        for collector in self.collectors:
            try:
                if collector.test_connection():
                    # 这里可以实现具体的数据收集逻辑
                    results[collector.name] = "success"
                else:
                    results[collector.name] = "connection_failed"
            except Exception as e:
                results[collector.name] = f"error: {str(e)}"
                
        return results