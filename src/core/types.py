"""
类型定义
"""
from typing import NamedTuple, List, Dict, Any, Optional, Union
from datetime import datetime
from decimal import Decimal
from enum import Enum


# 股票基本信息
class StockInfo(NamedTuple):
    """股票基本信息"""
    symbol: str  # 股票代码
    name: str    # 股票名称
    market: str  # 交易所代码
    industry: str  # 所属行业
    listing_date: datetime  # 上市日期


# K线数据
class KLineData(NamedTuple):
    """K线数据"""
    symbol: str      # 股票代码
    date: datetime   # 日期
    open: float      # 开盘价
    high: float      # 最高价
    low: float       # 最低价
    close: float     # 收盘价
    volume: int      # 成交量
    turnover: float  # 成交额


# 涨跌停信息
class LimitInfo(NamedTuple):
    """涨跌停信息"""
    symbol: str           # 股票代码
    date: datetime        # 日期
    limit_type: str       # 涨跌停类型 ('up' 或 'down')
    limit_price: float    # 涨跌停价格
    close_price: float    # 当日收盘价
    change_percent: float # 涨跌幅
    volume: int          # 成交量
    turnover: float      # 成交额
    reasons: List[str]   # 涨跌停原因


# 资金流向
class FundFlow(NamedTuple):
    """资金流向"""
    symbol: str      # 股票代码
    date: datetime   # 日期
    main_net_inflow: float  # 主力净流入
    small_net_inflow: float # 小单净流入
    big_net_inflow: float   # 大单净流入
    super_net_inflow: float # 超大单净流入


# 板块信息
class SectorInfo(NamedTuple):
    """板块信息"""
    sector_code: str  # 板块代码
    sector_name: str  # 板块名称
    stock_count: int  # 成分股数量
    avg_change: float # 平均涨跌幅
    limit_up_count: int  # 涨停股票数
    limit_down_count: int # 跌停股票数


# 分析结果
class AnalysisResult(NamedTuple):
    """分析结果"""
    symbol: str                    # 股票代码
    date: datetime                 # 分析日期
    score: float                   # 综合评分
    risk_level: str                # 风险等级
    factors: Dict[str, Any]        # 各项因子
    recommendations: List[str]     # 投资建议
    trend_prediction: Optional[str] # 趋势预测


# 回测结果
class BacktestResult(NamedTuple):
    """回测结果"""
    strategy_name: str        # 策略名称
    start_date: datetime      # 开始日期
    end_date: datetime        # 结束日期
    initial_capital: float    # 初始资金
    final_capital: float      # 最终资金
    total_return: float       # 总收益率
    annual_return: float      # 年化收益率
    volatility: float         # 波动率
    sharpe_ratio: float       # 夏普比率
    max_drawdown: float       # 最大回撤
    trades: List[Dict]        # 交易记录


# 预警信息
class AlertInfo(NamedTuple):
    """预警信息"""
    alert_id: str            # 预警ID
    symbol: str              # 股票代码
    alert_type: str          # 预警类型
    message: str             # 预警消息
    timestamp: datetime      # 时间戳
    severity: str            # 严重程度
    triggered_value: float   # 触发值
    threshold: float         # 阈值


# 任务状态
class TaskStatus(NamedTuple):
    """任务状态"""
    task_id: str          # 任务ID
    task_type: str        # 任务类型
    status: str           # 任务状态
    progress: float       # 进度百分比
    created_at: datetime  # 创建时间
    started_at: Optional[datetime]  # 开始时间
    completed_at: Optional[datetime]  # 完成时间
    result: Optional[Dict[str, Any]]  # 结果


# 市场指数
class IndexData(NamedTuple):
    """市场指数数据"""
    index_code: str       # 指数代码
    index_name: str       # 指数名称
    date: datetime        # 日期
    close: float          # 收盘点位
    change_amount: float  # 涨跌额
    change_percent: float # 涨跌幅
    volume: int          # 成交量
    turnover: float      # 成交额


# 数据源类型
DataSourceType = Union[str, int, float, bool, datetime, Decimal]
DataCollectionResult = Dict[str, Any]