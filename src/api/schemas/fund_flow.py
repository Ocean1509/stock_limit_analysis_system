"""
资金流向分析API响应模型
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field


class FundFlowAnalysisResult(BaseModel):
    """资金流向分析结果"""
    stock_code: str
    stock_name: str
    limit_direction: str  # UP-涨停, DOWN-跌停
    
    # 资金流向指标 - 使用Optional支持NULL值
    main_net_inflow: Optional[float] = None
    small_net_inflow: Optional[float] = None
    big_net_inflow: Optional[float] = None
    super_net_inflow: Optional[float] = None
    total_net_inflow: Optional[float] = None
    
    # 相对指标
    inflow_ratio: Optional[float] = None
    main_inflow_ratio: Optional[float] = None
    
    # 连续性指标
    inflow_continuity_3d: Optional[float] = None
    inflow_continuity_5d: Optional[float] = None
    inflow_trend: Optional[str] = None
    
    # 板块效应
    sector_inflow_rank: Optional[int] = None
    sector_inflow_ratio: Optional[float] = None
    sector_leader: Optional[str] = None
    
    # 评分
    inflow_strength_score: Optional[float] = None
    continuity_score: Optional[float] = None
    sector_effect_score: Optional[float] = None
    composite_score: float  # 综合评分
    risk_level: str  # 风险等级
    investment_suggestion: str  # 投资建议
    
    # 元数据
    analysis_notes: Optional[str] = None
    
    class Config:
        from_attributes = True


class InvestmentRecommendation(BaseModel):
    """投资推荐"""
    stock_code: str
    stock_name: str
    recommendation_type: str
    confidence_score: float  # 置信度评分
    expected_return: float  # 预期收益率(%)
    risk_level: str
    holding_period: str  # 持有期
    key_strengths: Optional[str] = None
    potential_risks: Optional[str] = None
    current_price: float
    target_price: float
    stop_loss_price: float
    
    class Config:
        from_attributes = True


class RiskAlert(BaseModel):
    """风险预警"""
    stock_code: str
    stock_name: str
    alert_type: str
    risk_level: str
    trigger_value: float
    threshold: float
    risk_description: str
    suggested_action: Optional[str] = None
    
    class Config:
        from_attributes = True


class DailySummary(BaseModel):
    """每日分析汇总"""
    analysis_date: date
    total_stocks_analyzed: int
    total_up_limit: int  # 涨停股票数
    total_down_limit: int  # 跌停股票数
    avg_composite_score: float
    top_stocks: List[FundFlowAnalysisResult]
    risk_alerts_count: int
    recommendations_count: int


class FundFlowAnalysisResponse(BaseModel):
    """资金流向分析API响应"""
    success: bool
    message: str
    data: List[FundFlowAnalysisResult]
    summary: Optional[DailySummary] = None