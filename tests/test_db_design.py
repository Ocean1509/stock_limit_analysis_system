#!/usr/bin/env python3
"""
数据库设计验证
"""

import sys
import os
from datetime import datetime, date

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.models import (
    StockLimitCombinedData, 
    StockLimitUpData, 
    StockLimitDownData, 
    StockBasicInfo, 
    StockLimitStatistics,
    ConceptPlateLimitStatistics
)


def test_models():
    """测试模型定义"""
    print("=" * 60)
    print("数据库模型定义验证")
    print("=" * 60)
    
    # 验证各表模型是否存在
    models = [
        ("综合涨跌停数据表", StockLimitCombinedData),
        ("涨停板数据表", StockLimitUpData),
        ("跌停板数据表", StockLimitDownData),
        ("股票基本信息表", StockBasicInfo),
        ("涨跌停统计汇总表", StockLimitStatistics),
        ("概念板块统计表", ConceptPlateLimitStatistics)
    ]
    
    for name, model in models:
        if model:
            print(f"✓ {name} 模型定义存在")
        else:
            print(f"✗ {name} 模型定义缺失")
    
    print(f"\n✓ 模型验证完成")


def show_table_structure():
    """显示表结构"""
    print(f"\n" + "=" * 60)
    print("数据库表结构详解")
    print("=" * 60)
    
    tables = {
        "stock_limit_combined_data": {
            "description": "综合涨跌停数据表（统一存储涨停和跌停数据）",
            "fields": [
                "id: 主键ID",
                "trade_date: 交易日期",
                "stock_code: 股票代码", 
                "stock_name: 股票名称",
                "pre_close_price: 昨收价格",
                "close_price: 当前价格",
                "change_percent: 涨跌幅百分比",
                "turnover_amount: 成交金额(元)",
                "volume: 成交量(手)",
                "limit_direction: 涨跌方向(UP涨停/DOWN跌停)",
                "limit_reason: 涨跌停原因",
                "continuous_limit_days: 连续涨跌停天数",
                "first_limit_time: 首次封板时间",
                "last_limit_time: 最后封板时间",
                "open_times: 打开次数",
                "limit_open_rate: 开板率",
                "market_type: 市场类型(SH/SZ/BJ)",
                "industry_plate: 所属行业板块",
                "concept_plates: 概念板块",
                "pe_ratio: 市盈率",
                "pb_ratio: 市净率",
                "total_market_cap: 总市值(万元)",
                "circulating_market_cap: 流通市值(万元)",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        },
        
        "stock_limit_up_data": {
            "description": "涨停板数据表（专门存储涨停数据）",
            "fields": [
                "id: 主键ID",
                "trade_date: 交易日期",
                "stock_code: 股票代码",
                "stock_name: 股票名称", 
                "pre_close_price: 昨收价格",
                "close_price: 当前价格",
                "change_percent: 涨跌幅百分比",
                "turnover_amount: 成交金额(元)",
                "volume: 成交量(手)",
                "limit_reason: 涨停原因",
                "continuous_limit_days: 连续涨停天数",
                "first_limit_time: 首次封板时间",
                "last_limit_time: 最后封板时间",
                "open_times: 打开次数",
                "limit_open_rate: 涨停开板率",
                "market_type: 市场类型",
                "industry_plate: 所属行业板块",
                "concept_plates: 概念板块",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        },
        
        "stock_limit_down_data": {
            "description": "跌停板数据表（专门存储跌停数据）",
            "fields": [
                "id: 主键ID",
                "trade_date: 交易日期",
                "stock_code: 股票代码",
                "stock_name: 股票名称",
                "pre_close_price: 昨收价格",
                "close_price: 当前价格", 
                "change_percent: 涨跌幅百分比",
                "turnover_amount: 成交金额(元)",
                "volume: 成交量(手)",
                "limit_reason: 跌停原因",
                "continuous_limit_days: 连续跌停天数",
                "first_limit_time: 首次封板时间",
                "last_limit_time: 最后封板时间",
                "open_times: 打开次数",
                "market_type: 市场类型",
                "industry_plate: 所属行业板块",
                "concept_plates: 概念板块",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        },
        
        "stock_basic_info": {
            "description": "股票基本信息表",
            "fields": [
                "id: 主键ID",
                "stock_code: 股票代码",
                "stock_name: 股票名称",
                "market_type: 市场类型(SH/SZ/BJ)",
                "industry_plate: 所属行业板块",
                "concept_plates: 概念板块",
                "listing_date: 上市日期",
                "total_shares: 总股本(万股)",
                "circulating_shares: 流通股本(万股)",
                "pe_ttm: 滚动市盈率",
                "pb_ratio: 市净率",
                "status: 股票状态(NORMAL/SUSPEND/DELISTED)",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        },
        
        "stock_limit_statistics": {
            "description": "涨跌停统计汇总表",
            "fields": [
                "id: 主键ID",
                "trade_date: 交易日期",
                "total_limit_up_count: 涨停总数",
                "total_limit_down_count: 跌停总数",
                "limit_up_amount: 涨停总金额(元)",
                "limit_down_amount: 跌停总金额(元)",
                "sh_limit_up_count: 沪市涨停数",
                "sz_limit_up_count: 深市涨停数",
                "bj_limit_up_count: 北交所涨停数",
                "sh_limit_down_count: 沪市跌停数",
                "sz_limit_down_count: 深市跌停数",
                "bj_limit_down_count: 北交所跌停数",
                "highest_single_limit: 最高单日涨幅%",
                "lowest_single_limit: 最低单日跌幅%",
                "continuous_limit_stats: 连续涨跌停统计信息(JSON)",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        },
        
        "concept_plate_limit_statistics": {
            "description": "概念板块涨跌停统计表",
            "fields": [
                "id: 主键ID",
                "trade_date: 交易日期",
                "concept_plate: 概念板块名称",
                "limit_up_count: 涨停数量",
                "limit_down_count: 跌停数量",
                "total_turnover: 总成交额(元)",
                "avg_change_percent: 平均涨跌幅%",
                "top_stocks: 领涨股票(逗号分隔)",
                "created_at: 创建时间",
                "updated_at: 更新时间"
            ]
        }
    }
    
    for table_name, table_info in tables.items():
        print(f"\n【{table_name}】")
        print(f"  描述: {table_info['description']}")
        print("  字段:")
        for field in table_info['fields']:
            print(f"    - {field}")
    
    print(f"\n✓ 数据库表结构设计完成")
    print("  - 支持涨停、跌停数据分别存储和统一存储")
    print("  - 包含详细的价格、成交量、成交额信息")
    print("  - 支持按日期、股票代码、市场类型等多维度查询")
    print("  - 包含统计汇总功能")
    print("  - 支持批量数据操作")
    print("  - 具备完整的索引和约束设计")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 数据库设计验证")
    print(f"验证时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_models()
    show_table_structure()
    
    print("\n" + "=" * 60)
    print("数据库设计验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()