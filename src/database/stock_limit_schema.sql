-- 股票涨跌停数据表设计
-- 用于存储某个时刻股票的涨跌停相关信息

-- 1. 涨停板数据表
CREATE TABLE IF NOT EXISTS stock_limit_up_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    trade_date DATE NOT NULL COMMENT '交易日期',
    stock_code VARCHAR(10) NOT NULL COMMENT '股票代码',
    stock_name VARCHAR(100) NOT NULL COMMENT '股票名称',
    pre_close_price DECIMAL(10, 3) COMMENT '昨收价格',
    close_price DECIMAL(10, 3) COMMENT '当前价格',
    change_percent DECIMAL(6, 2) COMMENT '涨跌幅百分比',
    turnover_amount BIGINT COMMENT '成交金额(元)',
    volume BIGINT COMMENT '成交量(手)',
    limit_reason VARCHAR(200) COMMENT '涨停原因',
    continuous_limit_days INT DEFAULT 1 COMMENT '连续涨停天数',
    first_limit_time TIME COMMENT '首次封板时间',
    last_limit_time TIME COMMENT '最后封板时间',
    open_times INT DEFAULT 0 COMMENT '打开次数',
    limit_open_rate DECIMAL(6, 2) COMMENT '涨停开板率',
    market_type ENUM('SH', 'SZ', 'BJ') COMMENT '市场类型',
    industry_plate VARCHAR(100) COMMENT '所属行业板块',
    concept_plates TEXT COMMENT '概念板块(逗号分隔)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_trade_date (trade_date),
    INDEX idx_stock_code (stock_code),
    INDEX idx_trade_date_code (trade_date, stock_code),
    UNIQUE KEY uk_date_code (trade_date, stock_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='涨停板数据表';

-- 2. 跌停板数据表
CREATE TABLE IF NOT EXISTS stock_limit_down_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    trade_date DATE NOT NULL COMMENT '交易日期',
    stock_code VARCHAR(10) NOT NULL COMMENT '股票代码',
    stock_name VARCHAR(100) NOT NULL COMMENT '股票名称',
    pre_close_price DECIMAL(10, 3) COMMENT '昨收价格',
    close_price DECIMAL(10, 3) COMMENT '当前价格',
    change_percent DECIMAL(6, 2) COMMENT '涨跌幅百分比',
    turnover_amount BIGINT COMMENT '成交金额(元)',
    volume BIGINT COMMENT '成交量(手)',
    limit_reason VARCHAR(200) COMMENT '跌停原因',
    continuous_limit_days INT DEFAULT 1 COMMENT '连续跌停天数',
    first_limit_time TIME COMMENT '首次封板时间',
    last_limit_time TIME COMMENT '最后封板时间',
    open_times INT DEFAULT 0 COMMENT '打开次数',
    market_type ENUM('SH', 'SZ', 'BJ') COMMENT '市场类型',
    industry_plate VARCHAR(100) COMMENT '所属行业板块',
    concept_plates TEXT COMMENT '概念板块(逗号分隔)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_trade_date (trade_date),
    INDEX idx_stock_code (stock_code),
    INDEX idx_trade_date_code (trade_date, stock_code),
    UNIQUE KEY uk_date_code (trade_date, stock_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='跌停板数据表';

-- 3. 综合涨跌停数据表（统一存储涨停和跌停数据）
CREATE TABLE IF NOT EXISTS stock_limit_combined_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    trade_date DATE NOT NULL COMMENT '交易日期',
    stock_code VARCHAR(10) NOT NULL COMMENT '股票代码',
    stock_name VARCHAR(100) NOT NULL COMMENT '股票名称',
    pre_close_price DECIMAL(10, 3) COMMENT '昨收价格',
    close_price DECIMAL(10, 3) COMMENT '当前价格',
    change_percent DECIMAL(6, 2) COMMENT '涨跌幅百分比',
    turnover_amount BIGINT COMMENT '成交金额(元)',
    volume BIGINT COMMENT '成交量(手)',
    limit_direction ENUM('UP', 'DOWN') NOT NULL COMMENT '涨跌方向: UP-涨停, DOWN-跌停',
    limit_reason VARCHAR(200) COMMENT '涨跌停原因',
    continuous_limit_days INT DEFAULT 1 COMMENT '连续涨跌停天数',
    first_limit_time TIME COMMENT '首次封板时间',
    last_limit_time TIME COMMENT '最后封板时间',
    open_times INT DEFAULT 0 COMMENT '打开次数',
    limit_open_rate DECIMAL(6, 2) COMMENT '开板率(仅涨停有效)',
    market_type ENUM('SH', 'SZ', 'BJ') COMMENT '市场类型',
    industry_plate VARCHAR(100) COMMENT '所属行业板块',
    concept_plates TEXT COMMENT '概念板块(逗号分隔)',
    pe_ratio DECIMAL(8, 2) COMMENT '市盈率',
    pb_ratio DECIMAL(6, 2) COMMENT '市净率',
    total_market_cap BIGINT COMMENT '总市值(万元)',
    circulating_market_cap BIGINT COMMENT '流通市值(万元)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_trade_date (trade_date),
    INDEX idx_stock_code (stock_code),
    INDEX idx_limit_direction (limit_direction),
    INDEX idx_trade_date_code (trade_date, stock_code),
    INDEX idx_trade_date_direction (trade_date, limit_direction),
    UNIQUE KEY uk_date_code_direction (trade_date, stock_code, limit_direction)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='综合涨跌停数据表';

-- 4. 股票基本信息表（关联使用）
CREATE TABLE IF NOT EXISTS stock_basic_info (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    stock_code VARCHAR(10) NOT NULL UNIQUE COMMENT '股票代码',
    stock_name VARCHAR(100) NOT NULL COMMENT '股票名称',
    market_type ENUM('SH', 'SZ', 'BJ') COMMENT '市场类型',
    industry_plate VARCHAR(100) COMMENT '所属行业板块',
    concept_plates TEXT COMMENT '概念板块(逗号分隔)',
    listing_date DATE COMMENT '上市日期',
    total_shares BIGINT COMMENT '总股本(万股)',
    circulating_shares BIGINT COMMENT '流通股本(万股)',
    pe_ttm DECIMAL(8, 2) COMMENT '滚动市盈率',
    pb_ratio DECIMAL(6, 2) COMMENT '市净率',
    status ENUM('NORMAL', 'SUSPEND', 'DELISTED') DEFAULT 'NORMAL' COMMENT '股票状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_stock_code (stock_code),
    INDEX idx_market_type (market_type),
    INDEX idx_industry_plate (industry_plate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='股票基本信息表';

-- 5. 涨跌停统计汇总表
CREATE TABLE IF NOT EXISTS stock_limit_statistics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    trade_date DATE NOT NULL COMMENT '交易日期',
    total_limit_up_count INT DEFAULT 0 COMMENT '涨停总数',
    total_limit_down_count INT DEFAULT 0 COMMENT '跌停总数',
    limit_up_amount BIGINT COMMENT '涨停总金额(元)',
    limit_down_amount BIGINT COMMENT '跌停总金额(元)',
    sh_limit_up_count INT DEFAULT 0 COMMENT '沪市涨停数',
    sz_limit_up_count INT DEFAULT 0 COMMENT '深市涨停数',
    bj_limit_up_count INT DEFAULT 0 COMMENT '北交所涨停数',
    sh_limit_down_count INT DEFAULT 0 COMMENT '沪市跌停数',
    sz_limit_down_count INT DEFAULT 0 COMMENT '深市跌停数',
    bj_limit_down_count INT DEFAULT 0 COMMENT '北交所跌停数',
    highest_single_limit DECIMAL(6, 2) COMMENT '最高单日涨幅%',
    lowest_single_limit DECIMAL(6, 2) COMMENT '最低单日跌幅%',
    continuous_limit_stats JSON COMMENT '连续涨跌停统计信息',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    UNIQUE KEY uk_trade_date (trade_date),
    INDEX idx_trade_date (trade_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='涨跌停统计汇总表';

-- 6. 涨停板概念板块统计表
CREATE TABLE IF NOT EXISTS concept_plate_limit_statistics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    trade_date DATE NOT NULL COMMENT '交易日期',
    concept_plate VARCHAR(100) NOT NULL COMMENT '概念板块名称',
    limit_up_count INT DEFAULT 0 COMMENT '涨停数量',
    limit_down_count INT DEFAULT 0 COMMENT '跌停数量',
    total_turnover BIGINT COMMENT '总成交额(元)',
    avg_change_percent DECIMAL(6, 2) COMMENT '平均涨跌幅%',
    top_stocks TEXT COMMENT '领涨股票(逗号分隔的股票代码)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    INDEX idx_trade_date (trade_date),
    INDEX idx_concept_plate (concept_plate),
    INDEX idx_trade_date_plate (trade_date, concept_plate),
    UNIQUE KEY uk_date_plate (trade_date, concept_plate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='概念板块涨跌停统计表';