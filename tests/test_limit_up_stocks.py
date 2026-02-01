#!/usr/bin/env python3
"""
测试文件：获取指定日期的涨停板股票信息
此脚本将获取2026年1月9日的涨停板股票列表
"""

import asyncio
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


async def test_get_limit_up_stocks():
    """获取指定日期的涨停板股票"""
    print("=" * 60)
    print("获取2026年1月9日涨停板股票信息")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    try:
        # 初始化采集器
        print("正在初始化AKShare采集器...")
        success = collector.initialize()
        print(f"初始化结果: {'成功' if success else '失败'}")
        
        if not success:
            print("无法初始化AKShare采集器，跳过测试")
            return
            
        # 设置目标日期
        target_date = datetime(2026, 1, 9)
        print(f"\n正在获取 {target_date.strftime('%Y-%m-%d')} 的涨停板股票...")
        
        # 获取当天所有股票的列表（用于遍历）
        print("正在获取股票列表...")
        stock_list = collector.fetch_stock_list()
        print(f"获取到 {len(stock_list)} 只股票")
        
        # 遫遍历股票，查找涨停板
        limit_up_stocks = []
        
        # 为了效率，我们只检查一部分股票，或者查找具体的涨停板数据
        print("正在查找涨停板股票...")
        
        # 方法1：通过获取个股历史数据来判断是否涨停
        # 由于无法直接获取涨停板列表，我们尝试通过获取个股数据来判断
        # 从股票列表中取一部分进行检查
        count = 0
        checked_symbols = set()  # 避免重复检查
        
        for stock in stock_list:
            symbol = stock.get('symbol', '')
            
            # 跳过无效股票代码或已检查过的股票
            if not symbol or len(symbol) != 6 or symbol in checked_symbols:
                continue
                
            # 只检查A股（以00、30、60开头的股票）
            if not (symbol.startswith(('00', '30', '60'))):
                continue
                
            checked_symbols.add(symbol)
            count += 1
            
            # 限制检查数量以提高效率
            if count > 50:  # 只检查前50只A股
                break
                
            try:
                # 获取该股票在目标日期的数据
                start_date = target_date
                end_date = target_date
                
                daily_data = collector.fetch_daily_data(symbol, start_date, end_date)
                
                if daily_data:
                    for data in daily_data:
                        change_percent = data.get('change_percent', 0)
                        
                        # 判断是否涨停（考虑不同板块的涨跌幅限制）
                        is_limit_up = False
                        limit_reason = ""
                        
                        # 根据股票代码判断涨跌幅限制
                        if symbol.startswith('68') or symbol.startswith('30'):  # 科创板、创业板
                            if change_percent >= 19.8:  # 考虑实际交易中的微小差异
                                is_limit_up = True
                                limit_reason = "20%涨停(科创/创业)"
                        elif symbol.startswith('002'):  # 注册制下的中小企业板
                            if change_percent >= 19.8:
                                is_limit_up = True
                                limit_reason = "20%涨停(注册制)"
                        elif symbol.startswith('00'):  # 普通中小板
                            if change_percent >= 9.8:  # 考虑实际交易中的微小差异
                                is_limit_up = True
                                limit_reason = "10%涨停(普通)"
                        elif symbol.startswith('60'):  # 普通主板
                            if change_percent >= 9.8:
                                is_limit_up = True
                                limit_reason = "10%涨停(普通)"
                        
                        if is_limit_up:
                            limit_up_info = {
                                'symbol': symbol,
                                'name': stock.get('name', 'Unknown'),
                                'date': data.get('date'),
                                'close': data.get('close'),
                                'change_percent': change_percent,
                                'reason': limit_reason,
                                'open': data.get('open'),
                                'high': data.get('high'),
                                'low': data.get('low'),
                                'volume': data.get('volume'),
                                'turnover': data.get('turnover')
                            }
                            limit_up_stocks.append(limit_up_info)
                            print(f"发现涨停板: {symbol} {stock.get('name', 'Unknown')} "
                                  f"涨幅: {change_percent:.2f}% {limit_reason}")
                            
            except Exception as e:
                # 某些股票在特定日期可能没有数据，跳过
                continue
        
        print(f"\n总共找到 {len(limit_up_stocks)} 只涨停板股票:")
        
        if limit_up_stocks:
            print("\n涨停板股票详情:")
            print("-" * 120)
            print(f"{'股票代码':<10} {'股票名称':<15} {'收盘价':<10} {'涨幅%':<10} {'原因':<15} {'开盘价':<10} {'最高价':<10} {'最低价':<10}")
            print("-" * 120)
            
            for stock in limit_up_stocks:
                print(f"{stock['symbol']:<10} {stock['name']:<15} {stock['close']:<10.2f} "
                      f"{stock['change_percent']:<10.2f} {stock['reason']:<15} {stock['open']:<10.2f} "
                      f"{stock['high']:<10.2f} {stock['low']:<10.2f}")
        else:
            print(f"\n在 {target_date.strftime('%Y-%m-%d')} 当天未找到符合条件的涨停板股票")
            print("可能原因:")
            print("1. 当天不是交易日")
            print("2. 数据尚未更新到该日期")
            print("3. 当天没有股票触及涨停板")
        
        # 另法2：尝试直接获取涨跌停统计数据
        print("\n" + "=" * 60)
        print("尝试获取涨跌停统计数据...")
        
        all_limit_data = []
        checked_symbols.clear()
        count = 0
        
        for stock in stock_list:
            symbol = stock.get('symbol', '')
            
            if not symbol or len(symbol) != 6 or symbol in checked_symbols:
                continue
                
            if not (symbol.startswith(('00', '30', '60'))):
                continue
                
            checked_symbols.add(symbol)
            count += 1
            
            if count > 50:
                break
                
            try:
                # 获取涨跌停数据
                start_date = target_date
                end_date = target_date
                limit_data = collector.fetch_limit_data(symbol, start_date, end_date)
                
                if limit_data:
                    for data in limit_data:
                        if data.get('limit_type') == 'up':
                            limit_info = {
                                'symbol': symbol,
                                'name': stock.get('name', 'Unknown'),
                                'date': data.get('date'),
                                'limit_type': data.get('limit_type'),
                                'limit_price': data.get('limit_price'),
                                'close_price': data.get('close_price'),
                                'change_percent': data.get('change_percent'),
                                'volume': data.get('volume'),
                                'turnover': data.get('turnover'),
                                'reason': data.get('limit_reason', '达到涨跌停限制')
                            }
                            all_limit_data.append(limit_info)
                            
            except Exception:
                continue
        
        if all_limit_data:
            print(f"\n通过涨跌停数据接口获取到 {len(all_limit_data)} 条涨停记录:")
            print("-" * 100)
            print(f"{'股票代码':<10} {'股票名称':<15} {'涨停价':<10} {'收盘价':<10} {'涨幅%':<10} {'成交量':<12} {'成交额':<15}")
            print("-" * 100)
            
            for data in all_limit_data:
                # 确保数据值不为None
                limit_price = data.get('limit_price') or 0.0
                close_price = data.get('close_price') or 0.0
                change_percent = data.get('change_percent') or 0.0
                volume = data.get('volume') or 0
                turnover = data.get('turnover') or 0.0
                
                print(f"{data['symbol']:<10} {data['name']:<15} {limit_price:<10.2f} "
                      f"{close_price:<10.2f} {change_percent:<10.2f} "
                      f"{volume:<12} {turnover:<15.2f}")
        else:
            print(f"\n通过涨跌停数据接口未获取到 {target_date.strftime('%Y-%m-%d')} 的涨停记录")
        
    except Exception as e:
        print(f"获取涨停板股票信息过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


async def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 涨停板股票获取测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    await test_get_limit_up_stocks()
    
    print("\n" + "=" * 60)
    print("涨停板股票获取测试完成")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())