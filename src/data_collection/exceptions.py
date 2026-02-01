#!/usr/bin/env python3
"""
数据采集模块异常定义
"""


class DataCollectionError(Exception):
    """数据采集相关的异常基类"""
    pass


class InvalidSymbolError(Exception):
    """无效股票代码异常"""
    def __init__(self, symbol):
        self.symbol = symbol
        super().__init__(f"无效的股票代码: {symbol}")


class DataValidationError(Exception):
    """数据验证异常"""
    pass


class DataSourceError(Exception):
    """数据源异常"""
    pass


class NetworkError(Exception):
    """网络连接异常"""
    pass