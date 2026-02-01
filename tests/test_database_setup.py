#!/usr/bin/env python3
"""
测试数据库设置和模型
"""

import sys
import os
from datetime import datetime, date

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db_connection import DatabaseManager
from src.database.models import StockLimitCombinedData, StockBasicInfo
from src.database.stock_limit_service import StockLimitDataService


def test_database_connection():
    """测试数据库连接"""
    print("=" * 60)
    print("测试数据库连接")
    print("=" * 60)
    
    try:
        # 创建数据库管理器
        db_manager = DatabaseManager(
            db_url='sqlite:///./test_stock_analysis.db'  # 使用SQLite进行测试
        )
        
        print("✓ 数据库管理器创建成功")
        
        # 初始化数据库（创建表）
        db_manager.init_database()
        print("✓ 数据库表创建成功")
        
        # 测试连接
        if db_manager.test_connection():
            print("✓ 数据库连接测试成功")
        else:
            print("✗ 数据库连接测试失败")
            return False
            
        print(f"✓ 数据库连接测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 数据库连接测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_model_creation():
    """测试模型创建"""
    print(f"\n" + "=" * 60)
    print("测试模型创建")
    print("=" * 60)
    
    try:
        # 创建一个涨跌停数据记录
        limit_data = StockLimitCombinedData(
            trade_date=date(2026, 1, 14),
            stock_code="000001",
            stock_name="平安银行",
            pre_close_price=10.00,
            close_price=11.00,
            change_percent=10.00,
            turnover_amount=10000000,
            volume=1000000,
            limit_direction="UP",
            limit_reason="业绩增长",
            continuous_limit_days=1,
            market_type="SZ"
        )
        
        print(f"✓ 涨跌停数据模型创建成功")
        print(f"  - 股票代码: {limit_data.stock_code}")
        print(f"  - 股票名称: {limit_data.stock_name}")
        print(f"  - 涨跌幅: {limit_data.change_percent}%")
        print(f"  - 涨跌方向: {limit_data.limit_direction}")
        
        # 创建一个股票基本信息记录
        basic_info = StockBasicInfo(
            stock_code="000001",
            stock_name="平安银行",
            market_type="SZ",
            industry_plate="银行",
            status="NORMAL"
        )
        
        print(f"✓ 股票基本信息模型创建成功")
        print(f"  - 股票代码: {basic_info.stock_code}")
        print(f"  - 股票名称: {basic_info.stock_name}")
        print(f"  - 行业板块: {basic_info.industry_plate}")
        
        print(f"✓ 模型创建测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 模型创建测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_data_service():
    """测试数据服务"""
    print(f"\n" + "=" * 60)
    print("测试数据服务")
    print("=" * 60)
    
    try:
        # 使用SQLite进行测试
        db_manager = DatabaseManager(db_url='sqlite:///./test_service.db')
        db_manager.init_database()
        
        with db_manager.get_session() as session:
            # 创建服务实例
            service = StockLimitDataService(session)
            print("✓ 数据服务创建成功")
            
            # 测试保存单条数据
            test_data = [{
                'date': date(2026, 1, 14),
                'symbol': '000001',
                'name': '平安银行',
                'pre_close_price': 10.00,
                'close_price': 11.00,
                'change_percent': 10.00,
                'turnover': 10000000,
                'volume': 1000000,
                'reason': '业绩增长',
                'zt_board_num': 1,
                'market_type': 'SZ'
            }]
            
            success = service.save_limit_data_batch(test_data, 'UP')
            if success:
                print("✓ 数据保存测试成功")
            else:
                print("✗ 数据保存测试失败")
                return False
            
            # 测试查询数据
            results = service.get_limit_data_by_date(date(2026, 1, 14))
            print(f"✓ 数据查询测试成功，查询到 {len(results)} 条记录")
            
            if results:
                result = results[0]
                print(f"  - 股票代码: {result['stock_code']}")
                print(f"  - 股票名称: {result['stock_name']}")
                print(f"  - 涨跌幅: {result['change_percent']}%")
            
            print(f"✓ 数据服务测试完成")
            return True
        
    except Exception as e:
        print(f"✗ 数据服务测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def show_database_schema():
    """显示数据库表结构"""
    print(f"\n" + "=" * 60)
    print("数据库表结构概览")
    print("=" * 60)
    
    tables_info = {
        "stock_limit_combined_data": [
            "综合涨跌停数据表（统一存储涨停和跌停数据）",
            "- trade_date: 交易日期",
            "- stock_code: 股票代码", 
            "- stock_name: 股票名称",
            "- change_percent: 涨跌幅",
            "- limit_direction: 涨跌方向",
            "- limit_reason: 涨跌停原因",
            "- turnover_amount: 成交金额",
            "- market_type: 市场类型"
        ],
        "stock_limit_up_data": [
            "涨停板数据表",
            "- 专门存储涨停股票数据",
            "- 包含封板时间、开板率等信息"
        ],
        "stock_limit_down_data": [
            "跌停板数据表", 
            "- 专门存储跌停股票数据",
            "- 包含封板时间等信息"
        ],
        "stock_basic_info": [
            "股票基本信息表",
            "- stock_code: 股票代码",
            "- stock_name: 股票名称", 
            "- market_type: 市场类型",
            "- industry_plate: 行业板块",
            "- concept_plates: 概念板块"
        ],
        "stock_limit_statistics": [
            "涨跌停统计汇总表",
            "- 按日期统计涨跌停数量",
            "- 包含市场分布、最值等信息"
        ],
        "concept_plate_limit_statistics": [
            "概念板块涨跌停统计表",
            "- 按概念板块统计涨跌停情况",
            "- 包含板块内领涨股票等信息"
        ]
    }
    
    for table_name, info in tables_info.items():
        print(f"\n【{table_name}】")
        for line in info:
            print(f"  {line}")
    
    print(f"\n✓ 数据库表结构设计完成")
    print("  - 支持涨停、跌停数据分别存储")
    print("  - 支持按日期、股票代码查询")
    print("  - 包含统计汇总功能")
    print("  - 支持批量数据操作")


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 数据库设计测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行测试
    tests = [
        ("数据库连接", test_database_connection),
        ("模型创建", test_model_creation),
        ("数据服务", test_data_service),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n正在执行: {test_name}")
        result = test_func()
        results.append((test_name, result))
    
    # 显示测试结果
    print(f"\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
    
    # 显示数据库设计概览
    show_database_schema()
    
    print("\n" + "=" * 60)
    print("数据库设计测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()