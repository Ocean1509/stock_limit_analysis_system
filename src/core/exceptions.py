"""
自定义异常定义
"""


class StockAnalysisException(Exception):
    """股票分析系统基础异常类"""
    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class DataCollectionError(StockAnalysisException):
    """数据采集异常"""
    pass


class DataProcessingError(StockAnalysisException):
    """数据处理异常"""
    pass


class AnalysisEngineError(StockAnalysisException):
    """分析引擎异常"""
    pass


class ValidationError(StockAnalysisException):
    """数据验证异常"""
    pass


class LimitCalculationError(StockAnalysisException):
    """涨跌停计算异常"""
    pass


class DatabaseConnectionError(StockAnalysisException):
    """数据库连接异常"""
    pass


class InsufficientDataError(StockAnalysisException):
    """数据不足异常"""
    def __init__(self, message: str = "所需数据不足，无法完成分析"):
        super().__init__(message, "INSUFFICIENT_DATA")


class InvalidSymbolError(StockAnalysisException):
    """无效股票代码异常"""
    def __init__(self, symbol: str):
        message = f"无效的股票代码: {symbol}"
        super().__init__(message, "INVALID_SYMBOL")


class UnsupportedMarketError(StockAnalysisException):
    """不支持的市场类型异常"""
    def __init__(self, market: str):
        message = f"不支持的市场类型: {market}"
        super().__init__(message, "UNSUPPORTED_MARKET")


class CalculationError(StockAnalysisException):
    """计算错误异常"""
    pass


class ModelNotTrainedError(StockAnalysisException):
    """模型未训练异常"""
    def __init__(self, model_name: str):
        message = f"模型 {model_name} 尚未训练，无法进行预测"
        super().__init__(message, "MODEL_NOT_TRAINED")