"""
东方财富数据采集器
"""
from datetime import datetime
from typing import Any, Dict, List
import requests
import pandas as pd
import logging
from .collector import DataCollector
from ..core.exceptions import DataCollectionError, InvalidSymbolError


class EastMoneyCollector(DataCollector):
    """东方财富数据采集器"""
    def __init__(self):
        super().__init__("EastMoney Collector", "基于东方财富网的数据采集器")
        self.base_url = "https://push2.eastmoney.com/api/qt/ulist.np/get"
        self.kline_url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Referer": "https://quote.eastmoney.com/"
        }
        
    def initialize(self) -> bool:
        """初始化数据源"""
        try:
            # 发送请求测试连接
            params = {
                'pn': 1,
                'pz': 1,
                'po': 1,
                'np': 1,
                'ut': 'bd1d9ddb04089700cf9c27f6f7426281',
                'fltt': 2,
                'invt': 2,
                'fid': 'f3',
                'fs': 'm:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23'
            }
            
            response = requests.get(self.base_url, headers=self.headers, params=params)
            self.is_initialized = response.status_code == 200
            return self.is_initialized
        except Exception as e:
            self.logger.error(f"东方财富数据源初始化失败: {str(e)}")
            return False
            
    def fetch_stock_list(self) -> List[Dict[str, Any]]:
        """获取股票列表"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 请求参数 - 获取沪深A股列表
            params = {
                'pn': 1,
                'pz': 5000,  # 假设最多5000只股票
                'po': 1,
                'np': 1,
                'ut': 'bd1d9ddb04089700cf9c27f6f7426281',
                'fltt': 2,
                'invt': 2,
                'fid': 'f3',
                'fs': 'm:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23',
                'fields': 'f12,f14,f2,f3,f8,f9,f10,f11,f13'
            }
            
            response = requests.get(self.base_url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            stock_list = []
            
            if 'data' in data and 'diff' in data['data']:
                for item in data['data']['diff']:
                    stock_info = {
                        'symbol': item.get('f12', ''),  # 股票代码
                        'name': item.get('f14', ''),   # 股票名称
                        'price': item.get('f2', 0),    # 最新价
                        'change_percent': item.get('f3', 0),  # 涨跌幅
                        'volume': item.get('f5', 0),   # 成交量
                        'turnover': item.get('f6', 0), # 成交额
                        'amplitude': item.get('f7', 0), # 振幅
                        'market': 'SH' if item.get('f12', '').startswith('6') else 'SZ' if item.get('f12', '').startswith(('0', '3')) else 'BJ'
                    }
                    stock_list.append(stock_info)
                    
            return stock_list
        except Exception as e:
            raise DataCollectionError(f"获取股票列表失败: {str(e)}")
            
    def fetch_daily_data(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取日线数据"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 确定市场代码
            if symbol.startswith('6'):
                secid = f"1.{symbol}"  # 上海市场
            else:
                secid = f"0.{symbol}"  # 深圳市场
                
            # 请求参数
            params = {
                'secid': secid,
                'ut': 'fa5fd1943c7b386f172d6893dbfba10b',
                'fields1': 'f1,f2,f3,f4,f5,f6',
                'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61',
                'klt': 101,  # 日K
                'fqt': 1,    # 前复权
                'beg': start_date.strftime("%Y%m%d"),
                'end': end_date.strftime("%Y%m%d")
            }
            
            response = requests.get(self.kline_url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            daily_data = []
            
            if 'data' in data and 'klines' in data['data']:
                for kline_str in data['data']['klines']:
                    # 解析K线数据字符串，格式为: 日期,开盘价,收盘价,最高价,最低价,成交量,成交额,振幅,涨跌幅,涨跌额,换手率
                    parts = kline_str.split(',')
                    if len(parts) >= 11:
                        daily_record = {
                            'symbol': symbol,
                            'date': datetime.strptime(parts[0], "%Y-%m-%d"),
                            'open': float(parts[1]),
                            'close': float(parts[2]),
                            'high': float(parts[3]),
                            'low': float(parts[4]),
                            'volume': int(float(parts[5])) if parts[5] != '' else 0,
                            'turnover': float(parts[6]) if parts[6] != '' else 0,
                            'amplitude': float(parts[7]) if parts[7] != '' else 0,
                            'change_percent': float(parts[8]) if parts[8] != '' else 0,
                            'change_amount': float(parts[9]) if parts[9] != '' else 0,
                            'turnover_rate': float(parts[10]) if parts[10] != '' else 0,
                        }
                        daily_data.append(daily_record)
                        
            return daily_data
        except Exception as e:
            raise DataCollectionError(f"获取日线数据失败: {str(e)}")
            
    def fetch_limit_data(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取涨跌停数据"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 获取日线数据，然后筛选出涨跌停
            daily_data = self.fetch_daily_data(symbol, start_date, end_date)
            limit_data = []
            
            for record in daily_data:
                # 判断是否涨停或跌停（这里简化处理，实际需要根据股票类型判断涨跌幅限制）
                change_pct = record.get('change_percent', 0)
                
                # 涨跌幅超过9.8%认为是涨停/跌停（考虑误差）
                if change_pct >= 9.8:
                    record['limit_type'] = 'up'
                    record['limit_reason'] = '达到涨停板限制'
                    limit_data.append(record)
                elif change_pct <= -9.8:
                    record['limit_type'] = 'down'
                    record['limit_reason'] = '达到跌停板限制'
                    limit_data.append(record)
                    
            return limit_data
        except Exception as e:
            raise DataCollectionError(f"获取涨跌停数据失败: {str(e)}")
            
    def fetch_sector_data(self, date: datetime) -> List[Dict[str, Any]]:
        """获取板块数据 - 概念板块和行业板块"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            sector_data = []
            
            # 获取行业板块排行
            industry_url = "https://push2.eastmoney.com/api/qt/clist/get"
            industry_params = {
                'pn': 1,
                'pz': 100,
                'po': 1,
                'np': 1,
                'ut': 'bd1d9ddb04089700cf9c27f6f7426281',
                'fltt': 2,
                'invt': 2,
                'fid': 'f3',
                'fs': 'm:90 t:2 f:!50',
                'fields': 'f12,f14,f3,f10,f8,f9,f2,f6,f5'
            }
            
            response = requests.get(industry_url, headers=self.headers, params=industry_params)
            response.raise_for_status()
            
            data = response.json()
            if 'data' in data and 'diff' in data['data']:
                for item in data['data']['diff']:
                    sector_info = {
                        'sector_code': item.get('f12', ''),
                        'sector_name': item.get('f14', ''),
                        'change_percent': item.get('f3', 0),
                        'volume': item.get('f5', 0),
                        'turnover': item.get('f6', 0),
                        'rise_count': item.get('f10', 0),  # 上涨家数
                        'fall_count': item.get('f9', 0),   # 下跌家数
                        'flat_count': item.get('f8', 0),   # 平盘家数
                        'date': date,
                    }
                    sector_data.append(sector_info)
                    
            return sector_data
        except Exception as e:
            raise DataCollectionError(f"获取板块数据失败: {str(e)}")
            
    def fetch_fund_flow(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取资金流向数据"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 东方财富资金流向API
            fund_flow_url = f"https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get"
            
            # 确定市场代码
            if symbol.startswith('6'):
                secid = f"1.{symbol}"  # 上海市场
            else:
                secid = f"0.{symbol}"  # 深圳市场
                
            params = {
                'lmt': 0,
                'klt': 101,
                'secid': secid,
                'fields1': 'f1,f2,f3,f7',
                'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64,f65'
            }
            
            response = requests.get(fund_flow_url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            fund_flow_data = []
            
            if 'data' in data and 'klines' in data['data']:
                for flow_str in data['data']['klines']:
                    # 解析资金流向数据字符串
                    parts = flow_str.split(',')
                    if len(parts) >= 15:
                        fund_flow_record = {
                            'symbol': symbol,
                            'date': datetime.strptime(parts[0], "%Y-%m-%d"),
                            'main_net_inflow': float(parts[1]) if parts[1] != '' else 0,  # 主力净流入
                            'super_net_inflow': float(parts[2]) if parts[2] != '' else 0,  # 超大单净流入
                            'large_net_inflow': float(parts[3]) if parts[3] != '' else 0,  # 大单净流入
                            'medium_net_inflow': float(parts[4]) if parts[4] != '' else 0,  # 中单净流入
                            'small_net_inflow': float(parts[5]) if parts[5] != '' else 0,  # 小单净流入
                            'main_inflow': float(parts[6]) if parts[6] != '' else 0,      # 主力流入
                            'main_outflow': float(parts[7]) if parts[7] != '' else 0,     # 主力流出
                        }
                        fund_flow_data.append(fund_flow_record)
                        
            return fund_flow_data
        except Exception as e:
            raise DataCollectionError(f"获取资金流向数据失败: {str(e)}")