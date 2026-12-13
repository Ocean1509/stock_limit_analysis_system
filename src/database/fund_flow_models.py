"""
资金流向分析相关数据模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Date, BigInteger, Numeric, JSON, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class FundFlowAnalysisResult(Base):
    """
    资金流向分析结果表模型
    用于存储涨跌停股票的资金流向分析结果
    """
    __tablename__ = 'fund_flow_analysis_results'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    analysis_date = Column(Date, nullable=False, comment='分析日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    limit_direction = Column(String(10), nullable=False, comment='涨跌方向: UP-涨停, DOWN-跌停')
    
    # 资金流向相关字段
    main_net_inflow = Column(Numeric(15, 3), comment='主力净流入(万元)')
    small_net_inflow = Column(Numeric(15, 3), comment='小单净流入(万元)')
    big_net_inflow = Column(Numeric(15, 3), comment='大单净流入(万元)')
    super_net_inflow = Column(Numeric(15, 3), comment='超大单净流入(万元)')
    total_net_inflow = Column(Numeric(15, 3), comment='总净流入(万元)')
    
    # 相对指标（相对于流通市值）
    inflow_ratio = Column(Numeric(8, 4), comment='净流入/流通市值比值')
    main_inflow_ratio = Column(Numeric(8, 4), comment='主力净流入/流通市值比值')
    
    # 连续性指标
    inflow_continuity_3d = Column(Numeric(8, 4), comment='3日资金流入连续性评分')
    inflow_continuity_5d = Column(Numeric(8, 4), comment='5日资金流入连续性评分')
    inflow_trend = Column(String(20), comment='资金流向趋势: INCREASING-增强, DECREASING-减弱, STABLE-稳定')
    
    # 板块效应
    sector_inflow_rank = Column(Integer, comment='所在板块资金流入排名')
    sector_inflow_ratio = Column(Numeric(8, 4), comment='板块资金流入占比')
    sector_leader = Column(String(5), comment='是否为板块龙头: YES, NO')
    
    # 评分维度
    inflow_strength_score = Column(Numeric(5, 2), comment='资金流入强度评分(0-100)')
    continuity_score = Column(Numeric(5, 2), comment='资金连续性评分(0-100)')
    sector_effect_score = Column(Numeric(5, 2), comment='板块效应评分(0-100)')
    
    # 技术面和基本面评分（后续可扩展）
    technical_score = Column(Numeric(5, 2), comment='技术面评分(0-100)')
    fundamental_score = Column(Numeric(5, 2), comment='基本面评分(0-100)')
    
    # 综合评分和风险等级
    composite_score = Column(Numeric(5, 2), comment='综合评分(0-100)')
    risk_level = Column(String(20), comment='风险等级: LOW, MEDIUM, HIGH, EXTREME')
    investment_suggestion = Column(String(50), comment='投资建议: STRONG_BUY, BUY, NEUTRAL, SELL, STRONG_SELL')
    
    # 原始数据引用
    daily_quote_id = Column(BigInteger, comment='关联的日线数据ID')
    limit_data_id = Column(BigInteger, comment='关联的涨跌停数据ID')
    fund_flow_id = Column(BigInteger, comment='关联的资金流向数据ID')
    
    # 分析元数据
    analysis_version = Column(String(20), default='1.0', comment='分析版本')
    confidence_level = Column(Numeric(4, 2), comment='分析置信度(0-1)')
    analysis_notes = Column(Text, comment='分析备注')
    
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 唯一约束：同一日期同一股票只保留一条分析结果
    __table_args__ = (UniqueConstraint('analysis_date', 'stock_code', name='uk_analysis_date_stock_code'),)


class SectorRotationAnalysis(Base):
    """
    板块轮动分析结果表
    分析资金在不同板块间的流动趋势
    """
    __tablename__ = 'sector_rotation_analysis'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    analysis_date = Column(Date, nullable=False, comment='分析日期')
    sector_type = Column(String(20), nullable=False, comment='板块类型: INDUSTRY-行业, CONCEPT-概念, REGION-地域')
    sector_code = Column(String(50), comment='板块代码')
    sector_name = Column(String(100), nullable=False, comment='板块名称')
    
    # 资金流向指标
    total_inflow = Column(Numeric(15, 3), comment='总流入资金(万元)')
    total_outflow = Column(Numeric(15, 3), comment='总流出资金(万元)')
    net_inflow = Column(Numeric(15, 3), comment='净流入资金(万元)')
    inflow_concentration = Column(Numeric(8, 4), comment='资金集中度(0-1)')
    
    # 板块表现指标
    avg_change_percent = Column(Numeric(8, 4), comment='平均涨跌幅(%)')
    limit_up_count = Column(Integer, comment='涨停股票数量')
    limit_down_count = Column(Integer, comment='跌停股票数量')
    strong_stock_count = Column(Integer, comment='强势股数量(涨幅>5%)')
    weak_stock_count = Column(Integer, comment='弱势股数量(跌幅>5%)')
    
    # 轮动分析
    rotation_trend = Column(String(20), comment='轮动趋势: INFLOW-资金流入, OUTFLOW-资金流出, STABLE-稳定')
    rotation_strength = Column(Numeric(5, 2), comment='轮动强度评分(0-100)')
    hot_level = Column(String(20), comment='热度等级: HOT-热门, WARM-温和, COLD-冷门')
    
    # 龙头股信息
    leader_stock = Column(String(10), comment='龙头股代码')
    leader_stock_name = Column(String(100), comment='龙头股名称')
    leader_inflow = Column(Numeric(15, 3), comment='龙头股净流入(万元)')
    
    # 分析结果
    sector_score = Column(Numeric(5, 2), comment='板块综合评分(0-100)')
    investment_priority = Column(String(20), comment='投资优先级: HIGH, MEDIUM, LOW')
    rotation_recommendation = Column(Text, comment='轮动建议')
    
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 唯一约束
    __table_args__ = (UniqueConstraint('analysis_date', 'sector_type', 'sector_name', 
                                     name='uk_sector_rotation_analysis'),)


class RiskAlertRecord(Base):
    """
    风险预警记录表
    记录检测到的风险信号
    """
    __tablename__ = 'risk_alert_records'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    alert_date = Column(Date, nullable=False, comment='预警日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    
    # 风险信息
    alert_type = Column(String(50), nullable=False, comment='预警类型')
    risk_level = Column(String(20), nullable=False, comment='风险等级: LOW, MEDIUM, HIGH, EXTREME')
    trigger_value = Column(Numeric(15, 3), comment='触发值')
    threshold = Column(Numeric(15, 3), comment='阈值')
    
    # 风险详情
    risk_description = Column(Text, comment='风险描述')
    risk_factors = Column(JSON, comment='风险因素JSON')
    suggested_action = Column(Text, comment='建议应对措施')
    
    # 状态管理
    alert_status = Column(String(20), default='ACTIVE', comment='预警状态: ACTIVE, RESOLVED, EXPIRED')
    resolved_date = Column(Date, comment='解决日期')
    resolved_reason = Column(Text, comment='解决原因')
    
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 索引优化
    __table_args__ = (UniqueConstraint('alert_date', 'stock_code', 'alert_type', 
                                     name='uk_risk_alert_record'),)


class InvestmentRecommendation(Base):
    """
    投资推荐表
    存储每日推荐关注股票
    """
    __tablename__ = 'investment_recommendations'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    recommendation_date = Column(Date, nullable=False, comment='推荐日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    
    # 推荐信息
    recommendation_type = Column(String(50), nullable=False, comment='推荐类型')
    confidence_score = Column(Numeric(5, 2), comment='置信度评分(0-100)')
    expected_return = Column(Numeric(8, 4), comment='预期收益率(%)')
    risk_level = Column(String(20), comment='风险等级')
    holding_period = Column(String(20), comment='建议持有期: SHORT-短线, MEDIUM-中线, LONG-长线')
    
    # 分析依据
    analysis_factors = Column(JSON, comment='分析因素JSON')
    key_strengths = Column(Text, comment='主要优势')
    potential_risks = Column(Text, comment='潜在风险')
    
    # 价格信息
    current_price = Column(Numeric(10, 3), comment='当前价格')
    target_price = Column(Numeric(10, 3), comment='目标价格')
    stop_loss_price = Column(Numeric(10, 3), comment='止损价格')
    
    # 状态跟踪
    recommendation_status = Column(String(20), default='ACTIVE', comment='推荐状态: ACTIVE, CLOSED, EXPIRED')
    performance_result = Column(Numeric(8, 4), comment='实际收益率(%)')
    close_reason = Column(Text, comment='关闭原因')
    
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 唯一约束
    __table_args__ = (UniqueConstraint('recommendation_date', 'stock_code', 'recommendation_type', 
                                     name='uk_investment_recommendation'),)