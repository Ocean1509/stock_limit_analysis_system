#!/usr/bin/env python3
"""
股票涨跌停数据模型
SQLAlchemy ORM模型定义
"""

from sqlalchemy import Column, Integer, String, DateTime, Date, Time, BigInteger, Numeric, Enum as SQLEnum, UniqueConstraint, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class StockLimitUpData(Base):
    """
    涨停板数据表模型
    """
    __tablename__ = 'stock_limit_up_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    trade_date = Column(Date, nullable=False, comment='交易日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    pre_close_price = Column(Numeric(10, 3), comment='昨收价格')
    close_price = Column(Numeric(10, 3), comment='当前价格')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅百分比')
    turnover_amount = Column(BigInteger, comment='成交金额(元)')
    volume = Column(BigInteger, comment='成交量(手)')
    limit_reason = Column(String(200), comment='涨停原因')
    continuous_limit_days = Column(Integer, default=1, comment='连续涨停天数')
    first_limit_time = Column(Time, comment='首次封板时间')
    last_limit_time = Column(Time, comment='最后封板时间')
    open_times = Column(Integer, default=0, comment='打开次数')
    limit_open_rate = Column(Numeric(6, 2), comment='涨停开板率')
    market_type = Column(SQLEnum('SH', 'SZ', 'BJ', name='market_type_enum'), comment='市场类型')
    industry_plate = Column(String(100), comment='所属行业板块')
    concept_plates = Column(String(500), comment='概念板块(逗号分隔)')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 添加组合唯一约束
    __table_args__ = (UniqueConstraint('trade_date', 'stock_code', name='uk_trade_date_stock_code'),)


class StockLimitDownData(Base):
    """
    跌停板数据表模型
    """
    __tablename__ = 'stock_limit_down_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    trade_date = Column(Date, nullable=False, comment='交易日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    pre_close_price = Column(Numeric(10, 3), comment='昨收价格')
    close_price = Column(Numeric(10, 3), comment='当前价格')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅百分比')
    turnover_amount = Column(BigInteger, comment='成交金额(元)')
    volume = Column(BigInteger, comment='成交量(手)')
    limit_reason = Column(String(200), comment='跌停原因')
    continuous_limit_days = Column(Integer, default=1, comment='连续跌停天数')
    first_limit_time = Column(Time, comment='首次封板时间')
    last_limit_time = Column(Time, comment='最后封板时间')
    open_times = Column(Integer, default=0, comment='打开次数')
    market_type = Column(SQLEnum('SH', 'SZ', 'BJ', name='market_type_enum'), comment='市场类型')
    industry_plate = Column(String(100), comment='所属行业板块')
    concept_plates = Column(String(500), comment='概念板块(逗号分隔)')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 添加组合唯一约束
    __table_args__ = (UniqueConstraint('trade_date', 'stock_code', name='uk_trade_date_stock_code'),)


class StockLimitCombinedData(Base):
    """
    综合涨跌停数据表模型（统一存储涨停和跌停数据）
    """
    __tablename__ = 'stock_limit_combined_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    trade_date = Column(Date, nullable=False, comment='交易日期')
    stock_code = Column(String(10), nullable=False, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    pre_close_price = Column(Numeric(10, 3), comment='昨收价格')
    close_price = Column(Numeric(10, 3), comment='当前价格')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅百分比')
    turnover_amount = Column(BigInteger, comment='成交金额(元)')
    volume = Column(BigInteger, comment='成交量(手)')
    limit_direction = Column(SQLEnum('UP', 'DOWN', name='limit_direction_enum'), nullable=False, comment='涨跌方向: UP-涨停, DOWN-跌停')
    limit_reason = Column(String(200), comment='涨跌停原因')
    continuous_limit_days = Column(Integer, default=1, comment='连续涨跌停天数')
    first_limit_time = Column(Time, comment='首次封板时间')
    last_limit_time = Column(Time, comment='最后封板时间')
    open_times = Column(Integer, default=0, comment='打开次数')
    limit_open_rate = Column(Numeric(6, 2), comment='开板率(仅涨停有效)')
    market_type = Column(SQLEnum('SH', 'SZ', 'BJ', name='market_type_enum'), comment='市场类型')
    industry_plate = Column(String(100), comment='所属行业板块')
    concept_plates = Column(String(500), comment='概念板块(逗号分隔)')
    pe_ratio = Column(Numeric(8, 2), comment='市盈率')
    pb_ratio = Column(Numeric(6, 2), comment='市净率')
    total_market_cap = Column(BigInteger, comment='总市值(万元)')
    circulating_market_cap = Column(BigInteger, comment='流通市值(万元)')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 添加组合唯一约束
    __table_args__ = (UniqueConstraint('trade_date', 'stock_code', name='uk_trade_date_stock_code'),)


class StockBasicInfo(Base):
    """
    股票基本信息表模型
    """
    __tablename__ = 'stock_basic_info'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    stock_code = Column(String(10), nullable=False, unique=True, comment='股票代码')
    stock_name = Column(String(100), nullable=False, comment='股票名称')
    market_type = Column(SQLEnum('SH', 'SZ', 'BJ', name='market_type_enum'), comment='市场类型')
    industry_plate = Column(String(100), comment='所属行业板块')
    concept_plates = Column(String(1000), comment='概念板块(逗号分隔)')
    listing_date = Column(Date, comment='上市日期')
    total_shares = Column(BigInteger, comment='总股本(万股)')
    circulating_shares = Column(BigInteger, comment='流通股本(万股)')
    pe_ttm = Column(Numeric(8, 2), comment='滚动市盈率')
    pb_ratio = Column(Numeric(6, 2), comment='市净率')
    status = Column(SQLEnum('NORMAL', 'SUSPEND', 'DELISTED', name='stock_status_enum'), 
                    default='NORMAL', comment='股票状态')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')


class StockLimitStatistics(Base):
    """
    涨跌停统计汇总表模型
    """
    __tablename__ = 'stock_limit_statistics'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    trade_date = Column(Date, nullable=False, comment='交易日期')
    total_limit_up_count = Column(Integer, default=0, comment='涨停总数')
    total_limit_down_count = Column(Integer, default=0, comment='跌停总数')
    limit_up_amount = Column(BigInteger, comment='涨停总金额(元)')
    limit_down_amount = Column(BigInteger, comment='跌停总金额(元)')
    sh_limit_up_count = Column(Integer, default=0, comment='沪市涨停数')
    sz_limit_up_count = Column(Integer, default=0, comment='深市涨停数')
    bj_limit_up_count = Column(Integer, default=0, comment='北交所涨停数')
    sh_limit_down_count = Column(Integer, default=0, comment='沪市跌停数')
    sz_limit_down_count = Column(Integer, default=0, comment='深市跌停数')
    bj_limit_down_count = Column(Integer, default=0, comment='北交所跌停数')
    highest_single_limit = Column(Numeric(6, 2), comment='最高单日涨幅%')
    lowest_single_limit = Column(Numeric(6, 2), comment='最低单日跌幅%')
    continuous_limit_stats = Column(String(2000), comment='连续涨跌停统计信息(JSON格式)')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')


class ConceptPlateLimitStatistics(Base):
    """
    概念板块涨跌停统计表模型
    """
    __tablename__ = 'concept_plate_limit_statistics'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    trade_date = Column(Date, nullable=False, comment='交易日期')
    concept_plate = Column(String(100), nullable=False, comment='概念板块名称')
    limit_up_count = Column(Integer, default=0, comment='涨停数量')
    limit_down_count = Column(Integer, default=0, comment='跌停数量')
    total_turnover = Column(BigInteger, comment='总成交额(元)')
    avg_change_percent = Column(Numeric(6, 2), comment='平均涨跌幅%')
    top_stocks = Column(String(1000), comment='领涨股票(逗号分隔的股票代码)')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')


class IndustrySectorData(Base):
    """
    行业板块数据表模型
    """
    __tablename__ = 'industry_sector_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    sector_name = Column(String(100), nullable=False, comment='板块名称')
    leader_stock = Column(String(100), comment='领涨股票')
    cons_num = Column(Integer, default=0, comment='成分股数量')
    drive_event = Column(Text, comment='驱动事件')
    data_date = Column(Date, comment='数据日期')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 修改唯一约束，使用板块名称和数据日期
    __table_args__ = (UniqueConstraint('data_date', 'sector_name', name='uk_data_date_sector_name'),)


class ConceptSectorData(Base):
    """
    概念板块数据表模型
    """
    __tablename__ = 'concept_sector_data'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    sector_name = Column(String(100), nullable=False, comment='板块名称')
    leader_stock = Column(String(100), comment='领涨股票')
    cons_num = Column(Integer, default=0, comment='成分股数量')
    drive_event = Column(Text, comment='驱动事件')
    data_date = Column(Date, comment='数据日期')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    # 修改唯一约束，使用板块名称和数据日期
    __table_args__ = (UniqueConstraint('data_date', 'sector_name', name='uk_concept_data_date_sector_name'),)


class IndustryFundFlowRank(Base):
    """
    行业板块资金流排名表模型
    """
    __tablename__ = 'industry_fund_flow_rank'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    sector_name = Column(String(100), nullable=False, comment='行业板块名称')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅%')
    net_inflow = Column(BigInteger, comment='净流入资金(元)')
    total_inflow = Column(BigInteger, comment='总流入资金(元)')
    total_outflow = Column(BigInteger, comment='总流出资金(元)')
    lead_stock = Column(String(20), comment='领涨股票代码')
    lead_stock_name = Column(String(100), comment='领涨股票名称')
    stock_count = Column(Integer, default=0, comment='成分股数量')
    avg_change = Column(Numeric(6, 2), comment='平均涨跌幅%')
    data_date = Column(Date, comment='数据日期')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    __table_args__ = (UniqueConstraint('data_date', 'sector_name', name='uk_industry_fund_flow_date_name'),)


class ConceptFundFlowRank(Base):
    """
    概念板块资金流排名表模型
    """
    __tablename__ = 'concept_fund_flow_rank'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    sector_name = Column(String(100), nullable=False, comment='概念板块名称')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅%')
    net_inflow = Column(BigInteger, comment='净流入资金(元)')
    total_inflow = Column(BigInteger, comment='总流入资金(元)')
    total_outflow = Column(BigInteger, comment='总流出资金(元)')
    lead_stock = Column(String(20), comment='领涨股票代码')
    lead_stock_name = Column(String(100), comment='领涨股票名称')
    stock_count = Column(Integer, default=0, comment='成分股数量')
    avg_change = Column(Numeric(6, 2), comment='平均涨跌幅%')
    data_date = Column(Date, comment='数据日期')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    __table_args__ = (UniqueConstraint('data_date', 'sector_name', name='uk_concept_fund_flow_date_name'),)


class RegionFundFlowRank(Base):
    """
    地域板块资金流排名表模型
    """
    __tablename__ = 'region_fund_flow_rank'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    region_name = Column(String(100), nullable=False, comment='地域名称')
    change_percent = Column(Numeric(6, 2), comment='涨跌幅%')
    net_inflow = Column(BigInteger, comment='净流入资金(元)')
    total_inflow = Column(BigInteger, comment='总流入资金(元)')
    total_outflow = Column(BigInteger, comment='总流出资金(元)')
    lead_stock = Column(String(20), comment='领涨股票代码')
    lead_stock_name = Column(String(100), comment='领涨股票名称')
    stock_count = Column(Integer, default=0, comment='成分股数量')
    avg_change = Column(Numeric(6, 2), comment='平均涨跌幅%')
    data_date = Column(Date, comment='数据日期')
    created_at = Column(DateTime, default=func.current_timestamp(), comment='创建时间')
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    
    __table_args__ = (UniqueConstraint('data_date', 'region_name', name='uk_region_fund_flow_date_name'),)