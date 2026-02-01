#!/usr/bin/env python3
"""
修复后的数据采集模块测试脚本
用于测试修复后的数据采集功能并查看执行结果
"""

import asyncio
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_collection.akshare_collector import AkShareCollector
from src.data_collection.scheduler import DataCollectionScheduler


async def test_akshare_collector_fixed():
    """测试修复后的AKShare数据采集器"""
    print("=" * 50)
    print("测试修复后的AKShare数据采集器")
    print("=" * 50)
    
    collector = AkShareCollector()
    
    try:
        # 初始化采集器
        print("正在初始化AKShare采集器...")
        success = collector.initialize()
        print(f"初始化结果: {'成功' if success else '失败'}")
        
        if not success:
            print("无法初始化AKShare采集器，跳过测试")
            return
            
        # 测试获取股票列表
        print("\n正在获取股票列表...")
        try:
            stock_list = collector.fetch_stock_list()
            print(f"获取到 {len(stock_list)} 只股票")
            if stock_list:
                print(f"前3只股票: {stock_list[:3]}")
        except Exception as e:
            print(f"获取股票列表失败: {str(e)}")
        
        # 测试获取日线数据 - 使用一个常见的股票代码
        print("\n正在获取日线数据...")
        try:
            # 使用一只常见股票测试（例如：平安银行 000001）
            test_symbol = "000001"
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)  # 获取最近5天的数据
            
            # 先检查这只股票是否存在
            stock_exists = any(stock['symbol'] == test_symbol for stock in stock_list[:50])
            if not stock_exists:
                # 如果000001不存在，使用列表中的第一只A股
                for stock in stock_list:
                    symbol = stock['symbol']
                    if symbol.startswith(('00', '30', '60')) and len(symbol) == 6:
                        test_symbol = symbol
                        break
                print(f"使用股票代码: {test_symbol}")
            
            daily_data = collector.fetch_daily_data(test_symbol, start_date, end_date)
            print(f"获取到 {len(daily_data)} 条日线数据")
            if daily_data:
                print(f"数据示例: {daily_data[0]}")
            else:
                print("未获取到日线数据，可能是指定日期范围内无交易数据")
        except Exception as e:
            print(f"获取日线数据失败: {str(e)}")
        
        # 测试获取涨跌停数据
        print("\n正在获取涨跌停数据...")
        try:
            test_symbol = "000001"
            # 先检查这只股票是否存在
            stock_exists = any(stock['symbol'] == test_symbol for stock in stock_list[:50])
            if not stock_exists:
                # 如果000001不存在，使用列表中的第一只A股
                for stock in stock_list:
                    symbol = stock['symbol']
                    if symbol.startswith(('00', '30', '60')) and len(symbol) == 6:
                        test_symbol = symbol
                        break
                print(f"使用股票代码: {test_symbol}")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)  # 获取最近30天的数据
            
            limit_data = collector.fetch_limit_data(test_symbol, start_date, end_date)
            print(f"获取到 {len(limit_data)} 条涨跌停数据")
            if limit_data:
                print(f"数据示例: {limit_data[0]}")
            else:
                print("未获取到涨跌停数据，可能是在指定时间内没有涨跌停")
        except Exception as e:
            print(f"获取涨跌停数据失败: {str(e)}")
            
        # 测试获取板块数据
        print("\n正在获取板块数据...")
        try:
            date = datetime.now()
            sector_data = collector.fetch_sector_data(date)
            print(f"获取到 {len(sector_data)} 条板块数据")
            if sector_data:
                print(f"数据示例: {sector_data[0]}")
            else:
                print("未获取到板块数据，可能是今天没有交易或数据尚未更新")
        except Exception as e:
            print(f"获取板块数据失败: {str(e)}")
            
        # 测试获取资金流向数据
        print("\n正在获取资金流向数据...")
        try:
            test_symbol = "000001"
            # 先检查这只股票是否存在
            stock_exists = any(stock['symbol'] == test_symbol for stock in stock_list[:50])
            if not stock_exists:
                # 如果000001不存在，使用列表中的第一只A股
                for stock in stock_list:
                    symbol = stock['symbol']
                    if symbol.startswith(('00', '30', '60')) and len(symbol) == 6:
                        test_symbol = symbol
                        break
                print(f"使用股票代码: {test_symbol}")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)
            
            fund_flow_data = collector.fetch_fund_flow(test_symbol, start_date, end_date)
            print(f"获取到 {len(fund_flow_data)} 条资金流向数据")
            if fund_flow_data:
                print(f"数据示例: {fund_flow_data[0]}")
            else:
                print("未获取到资金流向数据，可能是当前AKShare版本不支持或数据尚未更新")
        except Exception as e:
            print(f"获取资金流向数据失败: {str(e)}")
            
    except Exception as e:
        print(f"AKShare采集器测试过程中发生错误: {str(e)}")


async def test_scheduler_fixed():
    """测试修复后的数据采集调度器"""
    print("\n" + "=" * 50)
    print("测试修复后的数据采集调度器")
    print("=" * 50)
    
    scheduler = DataCollectionScheduler()
    
    # 添加采集器
    ak_collector = AkShareCollector()
    if ak_collector.initialize():
        scheduler.add_collector(ak_collector)
        print("已添加AKShare采集器到调度器")
    else:
        print("AKShare采集器初始化失败，无法添加到调度器")
        return
    
    # 测试执行单个任务
    print("\n正在执行日线数据采集任务...")
    try:
        await scheduler.collect_daily_data()
        print("日线数据采集任务完成")
    except Exception as e:
        print(f"日线数据采集任务失败: {str(e)}")
    
    print("\n正在执行涨跌停数据采集任务...")
    try:
        await scheduler.collect_limit_data()
        print("涨跌停数据采集任务完成")
    except Exception as e:
        print(f"涨跌停数据采集任务失败: {str(e)}")


async def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 修复后的数据采集模块测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 测试修复后的AKShare采集器
    await test_akshare_collector_fixed()
    
    # 测试修复后的调度器
    await test_scheduler_fixed()
    
    print("\n" + "=" * 50)
    print("修复后的数据采集模块测试完成")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())