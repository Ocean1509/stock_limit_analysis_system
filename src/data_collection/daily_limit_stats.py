#!/usr/bin/env python3
"""
每日涨跌停统计数据模块
提供标准方法获取和返回每日涨跌停数据
"""

import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
from .akshare_collector import AkShareCollector
from .exceptions import DataCollectionError


class DailyLimitStats:
    """
    每日涨跌停统计数据类
    提供标准化的涨跌停数据获取和处理方法
    """
    
    def __init__(self):
        self.collector = AkShareCollector()
        if not self.collector.initialize():
            raise RuntimeError("无法初始化数据采集器")
    
    def get_daily_limit_data(self, date: datetime) -> Dict[str, Any]:
        """
        获取指定日期的涨跌停统计数据
        
        Args:
            date: 目标日期
            
        Returns:
            包含涨跌停统计数据的字典
        """
        try:
            # 获取当日所有股票数据
            stock_list = self.collector.fetch_stock_list()
            
            # 存储涨跌停数据
            limit_up_stocks = []
            limit_down_stocks = []
            
            # 遍历股票列表获取涨跌停数据
            checked_symbols = set()
            processed_count = 0  # 计数器，限制处理的股票数量
            MAX_PROCESSED_STOCKS = 500  # 限制最多处理500只股票以提高性能
            
            for stock in stock_list:
                symbol = stock.get('symbol', '')
                
                # 跳过无效股票代码或已检查过的股票
                if not symbol or len(symbol) != 6 or symbol in checked_symbols:
                    continue
                    
                # 只检查A股（以00、30、60开头的股票）
                if not (symbol.startswith(('00', '30', '60', '68'))):
                    continue
                    
                checked_symbols.add(symbol)
                processed_count += 1
                
                # 限制处理的股票数量以提高性能
                if processed_count > MAX_PROCESSED_STOCKS:
                    print(f"警告: 为了性能考虑，只处理了前 {MAX_PROCESSED_STOCKS} 只股票，总共有 {len(stock_list)} 只股票")
                    break
                
                try:
                    # 获取该股票在目标日期的涨跌停数据
                    start_date = date
                    end_date = date
                    limit_data = self.collector.fetch_limit_data(symbol, start_date, end_date)
                    
                    if limit_data:
                        for data in limit_data:
                            stock_info = {
                                'symbol': symbol,
                                'name': stock.get('name', 'Unknown'),
                                'date': data.get('date'),
                                'limit_type': data.get('limit_type'),
                                'limit_price': data.get('limit_price'),
                                'close_price': data.get('close_price'),
                                'change_percent': data.get('change_percent'),
                                'volume': data.get('volume'),
                                'turnover': data.get('turnover'),
                                'reason': data.get('limit_reason', '达到涨跌停限制'),
                                'open_price': data.get('open'),
                                'high_price': data.get('high'),
                                'low_price': data.get('low'),
                            }
                            
                            if data.get('limit_type') == 'up':
                                limit_up_stocks.append(stock_info)
                            elif data.get('limit_type') == 'down':
                                limit_down_stocks.append(stock_info)
                                
                except Exception:
                    # 某些股票在特定日期可能没有数据，跳过
                    continue
            
            # 构建返回结果
            result = {
                'date': date.strftime('%Y-%m-%d'),
                'total_limit_up_count': len(limit_up_stocks),
                'total_limit_down_count': len(limit_down_stocks),
                'limit_up_stocks': sorted(limit_up_stocks, key=lambda x: x['change_percent'], reverse=True),
                'limit_down_stocks': sorted(limit_down_stocks, key=lambda x: x['change_percent']),
                'market_summary': self._generate_market_summary(limit_up_stocks, limit_down_stocks)
            }
            
            return result
            
        except Exception as e:
            raise DataCollectionError(f"获取涨跌停统计数据失败: {str(e)}")
    
    def _generate_market_summary(self, limit_up_stocks: List[Dict], limit_down_stocks: List[Dict]) -> Dict[str, Any]:
        """
        生成市场摘要统计
        
        Args:
            limit_up_stocks: 涨停股票列表
            limit_down_stocks: 跌停股票列表
            
        Returns:
            市场摘要统计信息
        """
        # 按板块统计涨停股票
        up_by_sector = {}
        down_by_sector = {}
        
        for stock in limit_up_stocks:
            # 根据股票代码前缀简单分类
            prefix = stock['symbol'][:2]
            sector = self._get_sector_by_prefix(prefix)
            
            if sector not in up_by_sector:
                up_by_sector[sector] = 0
            up_by_sector[sector] += 1
        
        for stock in limit_down_stocks:
            prefix = stock['symbol'][:2]
            sector = self._get_sector_by_prefix(prefix)
            
            if sector not in down_by_sector:
                down_by_sector[sector] = 0
            down_by_sector[sector] += 1
        
        # 计算平均涨幅/跌幅
        avg_up_change = sum(stock['change_percent'] for stock in limit_up_stocks) / len(limit_up_stocks) if limit_up_stocks else 0
        avg_down_change = sum(stock['change_percent'] for stock in limit_down_stocks) / len(limit_down_stocks) if limit_down_stocks else 0
        
        return {
            'limit_up_by_sector': up_by_sector,
            'limit_down_by_sector': down_by_sector,
            'average_up_change': round(avg_up_change, 2),
            'average_down_change': round(avg_down_change, 2),
            'total_limit_count': len(limit_up_stocks) + len(limit_down_stocks)
        }
    
    def _get_sector_by_prefix(self, prefix: str) -> str:
        """
        根据股票代码前缀获取板块分类
        
        Args:
            prefix: 股票代码前两位
            
        Returns:
            板块名称
        """
        if prefix in ['00', '30']:
            return '深市'
        elif prefix == '60':
            return '沪市'
        elif prefix == '68':
            return '科创板'
        elif prefix == '30':
            return '创业板'
        else:
            return '其他'
    
    def get_recent_limit_data(self, days: int = 1) -> List[Dict[str, Any]]:
        """
        获取最近N个交易日的涨跌停统计数据
        
        Args:
            days: 获取天数，默认为1天
            
        Returns:
            最近N天的涨跌停统计数据列表
        """
        results = []
        
        for i in range(days):
            # 获取N天前的日期
            target_date = datetime.now() - pd.Timedelta(days=i)
            
            # 尝试获取数据，如果是非交易日则跳过
            try:
                daily_data = self.get_daily_limit_data(target_date)
                results.append(daily_data)
            except Exception:
                # 如果是节假日或非交易日，跳过
                continue
        
        return results
    
    def get_top_limit_stocks(self, limit_type: str = 'up', count: int = 10) -> List[Dict[str, Any]]:
        """
        获取涨停或跌停排行榜
        
        Args:
            limit_type: 涨跌类型，'up'表示涨停，'down'表示跌停
            count: 返回数量
            
        Returns:
            涨跌停排行榜数据
        """
        if limit_type not in ['up', 'down']:
            raise ValueError("limit_type 必须是 'up' 或 'down'")
        
        # 获取今日数据
        today_data = self.get_daily_limit_data(datetime.now())
        
        if limit_type == 'up':
            stocks = today_data['limit_up_stocks']
        else:
            stocks = today_data['limit_down_stocks']
        
        # 按涨幅排序并返回前count只
        return stocks[:count]


# 便捷函数，方便其他模块调用
def get_daily_limit_statistics(date: datetime) -> Dict[str, Any]:
    """
    便捷函数：获取指定日期的涨跌停统计数据
    
    Args:
        date: 目标日期
        
    Returns:
        涨跌停统计数据
    """
    stats = DailyLimitStats()
    return stats.get_daily_limit_data(date)


def get_today_limit_statistics() -> Dict[str, Any]:
    """
    便捷函数：获取今日涨跌停统计数据
    
    Returns:
        今日涨跌停统计数据
    """
    return get_daily_limit_statistics(datetime.now())


def get_top_limit_rankings(limit_type: str = 'up', count: int = 10) -> List[Dict[str, Any]]:
    """
    便捷函数：获取涨停或跌停排行榜
    
    Args:
        limit_type: 涨跌类型，'up'表示涨停，'down'表示跌停
        count: 返回数量
        
    Returns:
        涨跌停排行榜数据
    """
    stats = DailyLimitStats()
    return stats.get_top_limit_stocks(limit_type, count)
