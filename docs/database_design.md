# 数据库设计文档

## 1. 概述

本文档描述股票涨停跌停分析系统的数据库设计方案，采用PostgreSQL作为主要数据存储。

## 2. 数据库表结构

### 2.1 股票基础信息表 (stocks)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| name | VARCHAR(100) | 否 | 否 | 股票名称 |
| market | VARCHAR(10) | 否 | 否 | 交易所代码(SH/SZ/BJ) |
| industry | VARCHAR(50) | 否 | 是 | 所属行业 |
| area | VARCHAR(50) | 否 | 是 | 所属地区 |
| listing_date | DATE | 否 | 是 | 上市日期 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |
| updated_at | TIMESTAMP | 否 | 否 | 更新时间 |

### 2.2 日线数据表 (daily_quotes)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| trade_date | DATE | 否 | 否 | 交易日期 |
| open | DECIMAL(10,3) | 否 | 否 | 开盘价 |
| high | DECIMAL(10,3) | 否 | 否 | 最高价 |
| low | DECIMAL(10,3) | 否 | 否 | 最低价 |
| close | DECIMAL(10,3) | 否 | 否 | 收盘价 |
| volume | BIGINT | 否 | 否 | 成交量 |
| turnover | DECIMAL(15,3) | 否 | 否 | 成交额 |
| amplitude | DECIMAL(5,2) | 否 | 是 | 振幅(%) |
| change_percent | DECIMAL(5,2) | 否 | 是 | 涨跌幅(%) |
| change_amount | DECIMAL(10,3) | 否 | 是 | 涨跌额 |
| turnover_rate | DECIMAL(5,2) | 否 | 是 | 换手率(%) |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.3 涨跌停数据表 (limit_info)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| trade_date | DATE | 否 | 否 | 交易日期 |
| limit_type | VARCHAR(10) | 否 | 否 | 涨跌停类型(up/down) |
| limit_price | DECIMAL(10,3) | 否 | 否 | 涨跌停价格 |
| close_price | DECIMAL(10,3) | 否 | 否 | 收盘价 |
| change_percent | DECIMAL(5,2) | 否 | 否 | 涨跌幅(%) |
| volume | BIGINT | 否 | 否 | 成交量 |
| turnover | DECIMAL(15,3) | 否 | 否 | 成交额 |
| reason | TEXT | 否 | 是 | 涨跌停原因 |
| is_st | BOOLEAN | 否 | 是 | 是否ST股票 |
| limit_ratio | DECIMAL(5,2) | 否 | 是 | 涨跌幅限制(%) |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.4 板块信息表 (sectors)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| sector_code | VARCHAR(20) | 否 | 否 | 板块代码 |
| sector_name | VARCHAR(100) | 否 | 否 | 板块名称 |
| sector_type | VARCHAR(50) | 否 | 是 | 板块类型 |
| parent_sector | VARCHAR(20) | 否 | 是 | 父级板块 |
| description | TEXT | 否 | 是 | 板块描述 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |
| updated_at | TIMESTAMP | 否 | 否 | 更新时间 |

### 2.5 板块成分股关联表 (sector_stocks)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| sector_code | VARCHAR(20) | 否 | 否 | 板块代码 |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| weight | DECIMAL(5,2) | 否 | 是 | 权重(%) |
| is_active | BOOLEAN | 否 | 否 | 是否有效 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.6 资金流向表 (fund_flows)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| trade_date | DATE | 否 | 否 | 交易日期 |
| main_net_inflow | DECIMAL(15,3) | 否 | 是 | 主力净流入 |
| small_net_inflow | DECIMAL(15,3) | 否 | 是 | 小单净流入 |
| big_net_inflow | DECIMAL(15,3) | 否 | 是 | 大单净流入 |
| super_net_inflow | DECIMAL(15,3) | 否 | 是 | 超大单净流入 |
| main_inflow | DECIMAL(15,3) | 否 | 是 | 主力流入 |
| main_outflow | DECIMAL(15,3) | 否 | 是 | 主力流出 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.7 分析结果表 (analysis_results)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| analysis_date | DATE | 否 | 否 | 分析日期 |
| analysis_type | VARCHAR(50) | 否 | 否 | 分析类型 |
| score | DECIMAL(5,2) | 否 | 是 | 评分 |
| risk_level | VARCHAR(20) | 否 | 是 | 风险等级 |
| result_data | JSONB | 否 | 是 | 分析结果JSON数据 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.8 策略表 (strategies)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| strategy_name | VARCHAR(100) | 否 | 否 | 策略名称 |
| strategy_type | VARCHAR(50) | 否 | 否 | 策略类型 |
| description | TEXT | 否 | 是 | 策略描述 |
| parameters | JSONB | 否 | 是 | 策略参数 |
| is_enabled | BOOLEAN | 否 | 否 | 是否启用 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |
| updated_at | TIMESTAMP | 否 | 否 | 更新时间 |

### 2.9 策略回测结果表 (backtest_results)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| strategy_id | INTEGER | 否 | 否 | 策略ID |
| backtest_name | VARCHAR(100) | 否 | 否 | 回测名称 |
| start_date | DATE | 否 | 否 | 开始日期 |
| end_date | DATE | 否 | 否 | 结束日期 |
| initial_capital | DECIMAL(15,3) | 否 | 否 | 初始资金 |
| final_capital | DECIMAL(15,3) | 否 | 否 | 最终资金 |
| total_return | DECIMAL(8,4) | 否 | 否 | 总收益率 |
| annual_return | DECIMAL(8,4) | 否 | 否 | 年化收益率 |
| volatility | DECIMAL(8,4) | 否 | 否 | 波动率 |
| sharpe_ratio | DECIMAL(8,4) | 否 | 否 | 夏普比率 |
| max_drawdown | DECIMAL(8,4) | 否 | 否 | 最大回撤 |
| win_rate | DECIMAL(5,2) | 否 | 是 | 胜率(%) |
| trade_count | INTEGER | 否 | 否 | 交易次数 |
| result_details | JSONB | 否 | 是 | 详细结果 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

### 2.10 预警规则表 (alert_rules)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| symbol | VARCHAR(10) | 否 | 是 | 股票代码 |
| alert_type | VARCHAR(50) | 否 | 否 | 预警类型 |
| threshold | DECIMAL(10,3) | 否 | 否 | 阈值 |
| comparison_operator | VARCHAR(10) | 否 | 否 | 比较操作符(>, <, =, >=, <=) |
| is_enabled | BOOLEAN | 否 | 否 | 是否启用 |
| notification_methods | TEXT[] | 否 | 是 | 通知方式数组 |
| description | TEXT | 否 | 是 | 预警描述 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |
| updated_at | TIMESTAMP | 否 | 否 | 更新时间 |

### 2.11 预警记录表 (alert_records)

| 字段名 | 类型 | 是否主键 | 是否为空 | 说明 |
|--------|------|----------|----------|------|
| id | SERIAL | 是 | 否 | 主键ID |
| rule_id | INTEGER | 否 | 否 | 预警规则ID |
| symbol | VARCHAR(10) | 否 | 否 | 股票代码 |
| alert_type | VARCHAR(50) | 否 | 否 | 预警类型 |
| trigger_value | DECIMAL(10,3) | 否 | 否 | 触发值 |
| threshold | DECIMAL(10,3) | 否 | 否 | 阈值 |
| message | TEXT | 否 | 否 | 预警消息 |
| severity | VARCHAR(20) | 否 | 否 | 严重程度 |
| notified | BOOLEAN | 否 | 否 | 是否已通知 |
| notified_at | TIMESTAMP | 否 | 是 | 通知时间 |
| created_at | TIMESTAMP | 否 | 否 | 创建时间 |

## 3. 索引设计

### 3.1 基础索引

```sql
-- 股票代码索引
CREATE INDEX idx_stocks_symbol ON stocks(symbol);

-- 交易日期索引
CREATE INDEX idx_daily_quotes_trade_date ON daily_quotes(trade_date);
CREATE INDEX idx_limit_info_trade_date ON limit_info(trade_date);

-- 股票代码+日期复合索引
CREATE INDEX idx_daily_quotes_symbol_date ON daily_quotes(symbol, trade_date DESC);
CREATE INDEX idx_limit_info_symbol_date ON limit_info(symbol, trade_date DESC);

-- 板块代码索引
CREATE INDEX idx_sectors_code ON sectors(sector_code);

-- 预警规则启用状态索引
CREATE INDEX idx_alert_rules_enabled ON alert_rules(is_enabled) WHERE is_enabled = true;
```

### 3.2 性能优化索引

```sql
-- 涨跌幅排序索引
CREATE INDEX idx_daily_quotes_change_percent ON daily_quotes(change_percent DESC) WHERE change_percent > 9.5;
CREATE INDEX idx_limit_info_type_date ON limit_info(limit_type, trade_date DESC);

-- 分析结果类型索引
CREATE INDEX idx_analysis_results_type_date ON analysis_results(analysis_type, analysis_date DESC);
```

## 4. 数据分区

对大数据量表进行分区：

```sql
-- 日线数据按年分区
CREATE TABLE daily_quotes_y2023 PARTITION OF daily_quotes
    FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

CREATE TABLE daily_quotes_y2024 PARTITION OF daily_quotes
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```