"""
数据清洗器
"""
from datetime import datetime
from typing import Any, Dict, List
import pandas as pd
import numpy as np
import logging
from ..core.base_class import BaseProcessor
from ..core.exceptions import DataProcessingError, ValidationError


class DataCleaner(BaseProcessor):
    """数据清洗器"""
    def __init__(self):
        super().__init__()
        
    def clean_stock_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗股票数据"""
        cleaned_data = []
        
        for item in data:
            try:
                # 基础验证
                if not item or not isinstance(item, dict):
                    continue
                    
                # 清洗字段
                cleaned_item = {
                    'symbol': self._clean_symbol(item.get('symbol')),
                    'name': self._clean_text(item.get('name')),
                    'market': self._clean_text(item.get('market')).upper() if item.get('market') else '',
                    'industry': self._clean_text(item.get('industry')),
                    'area': self._clean_text(item.get('area')),
                    'listing_date': self._clean_date(item.get('listing_date')),
                    'price': self._clean_numeric(item.get('price')),
                    'change_percent': self._clean_numeric(item.get('change_percent')),
                    'volume': self._clean_numeric(item.get('volume'), is_integer=True),
                    'turnover': self._clean_numeric(item.get('turnover')),
                    'amplitude': self._clean_numeric(item.get('amplitude')),
                }
                
                # 移除空值字段
                cleaned_item = {k: v for k, v in cleaned_item.items() if v is not None}
                
                # 验证必要字段
                if cleaned_item.get('symbol') and cleaned_item.get('name'):
                    cleaned_data.append(cleaned_item)
                    
            except Exception as e:
                self.logger.warning(f"清洗股票数据时跳过记录: {str(e)}, 数据: {item}")
                
        return cleaned_data
        
    def clean_daily_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗日线数据"""
        cleaned_data = []
        
        for item in data:
            try:
                # 基础验证
                if not item or not isinstance(item, dict):
                    continue
                    
                # 清洗字段
                symbol = self._clean_symbol(item.get('symbol'))
                date = self._clean_date(item.get('date'))
                
                # 清洗价格数据
                open_price = self._clean_numeric(item.get('open'))
                high_price = self._clean_numeric(item.get('high'))
                low_price = self._clean_numeric(item.get('low'))
                close_price = self._clean_numeric(item.get('close'))
                
                # 修正价格关系
                if all(p is not None for p in [open_price, high_price, low_price, close_price]):
                    # 确保最高价不低于其他价格
                    high_price = max(high_price, open_price, close_price)
                    # 确保最低价不高于其他价格
                    low_price = min(low_price, open_price, close_price)
                
                # 清洗成交量和成交额
                volume = self._clean_numeric(item.get('volume'), is_integer=True)
                turnover = self._clean_numeric(item.get('turnover'))
                
                cleaned_item = {
                    'symbol': symbol,
                    'date': date,
                    'open': open_price,
                    'high': high_price,
                    'low': low_price,
                    'close': close_price,
                    'volume': volume,
                    'turnover': turnover,
                    'amplitude': self._clean_numeric(item.get('amplitude')),
                    'change_percent': self._clean_numeric(item.get('change_percent')),
                    'change_amount': self._clean_numeric(item.get('change_amount')),
                    'turnover_rate': self._clean_numeric(item.get('turnover_rate')),
                }
                
                # 移除空值字段
                cleaned_item = {k: v for k, v in cleaned_item.items() if v is not None}
                
                # 验证必要字段
                if cleaned_item.get('symbol') and cleaned_item.get('date'):
                    # 进一步验证数据合理性
                    if self._validate_daily_data_item(cleaned_item):
                        cleaned_data.append(cleaned_item)
                        
            except Exception as e:
                self.logger.warning(f"清洗日线数据时跳过记录: {str(e)}, 数据: {item}")
                
        return cleaned_data
        
    def clean_limit_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗涨跌停数据"""
        cleaned_data = []
        
        for item in data:
            try:
                # 基础验证
                if not item or not isinstance(item, dict):
                    continue
                    
                # 清洗字段
                symbol = self._clean_symbol(item.get('symbol'))
                date = self._clean_date(item.get('date'))
                limit_type = self._clean_limit_type(item.get('limit_type'))
                
                if not all([symbol, date, limit_type]):
                    continue
                    
                # 清洗价格数据
                limit_price = self._clean_numeric(item.get('limit_price'))
                close_price = self._clean_numeric(item.get('close_price'))
                change_percent = self._clean_numeric(item.get('change_percent'))
                
                # 清洗成交量和成交额
                volume = self._clean_numeric(item.get('volume'), is_integer=True)
                turnover = self._clean_numeric(item.get('turnover'))
                
                cleaned_item = {
                    'symbol': symbol,
                    'date': date,
                    'limit_type': limit_type,
                    'limit_price': limit_price,
                    'close_price': close_price,
                    'change_percent': change_percent,
                    'volume': volume,
                    'turnover': turnover,
                    'limit_reason': self._clean_text(item.get('limit_reason')),
                }
                
                # 移除空值字段
                cleaned_item = {k: v for k, v in cleaned_item.items() if v is not None}
                
                # 验证数据合理性
                if self._validate_limit_data_item(cleaned_item):
                    cleaned_data.append(cleaned_item)
                    
            except Exception as e:
                self.logger.warning(f"清洗涨跌停数据时跳过记录: {str(e)}, 数据: {item}")
                
        return cleaned_data
        
    def clean_sector_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗板块数据"""
        cleaned_data = []
        
        for item in data:
            try:
                # 基础验证
                if not item or not isinstance(item, dict):
                    continue
                    
                # 清洗字段
                cleaned_item = {
                    'sector_code': self._clean_text(item.get('sector_code')),
                    'sector_name': self._clean_text(item.get('sector_name')),
                    'stock_code': self._clean_symbol(item.get('stock_code')),
                    'stock_name': self._clean_text(item.get('stock_name')),
                    'date': self._clean_date(item.get('date')),
                    'close': self._clean_numeric(item.get('close')),
                    'change_percent': self._clean_numeric(item.get('change_percent')),
                    'volume': self._clean_numeric(item.get('volume'), is_integer=True),
                    'turnover': self._clean_numeric(item.get('turnover')),
                    'stock_count': self._clean_numeric(item.get('stock_count'), is_integer=True),
                    'avg_change': self._clean_numeric(item.get('avg_change')),
                    'limit_up_count': self._clean_numeric(item.get('limit_up_count'), is_integer=True),
                    'limit_down_count': self._clean_numeric(item.get('limit_down_count'), is_integer=True),
                }
                
                # 移除空值字段
                cleaned_item = {k: v for k, v in cleaned_item.items() if v is not None}
                
                # 验证必要字段
                if cleaned_item.get('sector_code') or cleaned_item.get('sector_name'):
                    cleaned_data.append(cleaned_item)
                    
            except Exception as e:
                self.logger.warning(f"清洗板块数据时跳过记录: {str(e)}, 数据: {item}")
                
        return cleaned_data
        
    def clean_fund_flow_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗资金流向数据"""
        cleaned_data = []
        
        for item in data:
            try:
                # 基础验证
                if not item or not isinstance(item, dict):
                    continue
                    
                # 清洗字段
                cleaned_item = {
                    'symbol': self._clean_symbol(item.get('symbol')),
                    'date': self._clean_date(item.get('date')),
                    'main_net_inflow': self._clean_numeric(item.get('main_net_inflow')),
                    'small_net_inflow': self._clean_numeric(item.get('small_net_inflow')),
                    'big_net_inflow': self._clean_numeric(item.get('big_net_inflow')),
                    'super_net_inflow': self._clean_numeric(item.get('super_net_inflow')),
                    'main_inflow': self._clean_numeric(item.get('main_inflow')),
                    'main_outflow': self._clean_numeric(item.get('main_outflow')),
                    'total_funds_inflow': self._clean_numeric(item.get('total_funds_inflow')),
                }
                
                # 移除空值字段
                cleaned_item = {k: v for k, v in cleaned_item.items() if v is not None}
                
                # 验证必要字段
                if cleaned_item.get('symbol') and cleaned_item.get('date'):
                    cleaned_data.append(cleaned_item)
                    
            except Exception as e:
                self.logger.warning(f"清洗资金流向数据时跳过记录: {str(e)}, 数据: {item}")
                
        return cleaned_data
        
    def _clean_symbol(self, symbol: Any) -> str:
        """清洗股票代码"""
        if not symbol:
            return ""
            
        # 转换为字符串并移除空白字符
        symbol = str(symbol).strip()
        
        # 移除所有非数字字符，保留6位
        cleaned = ''.join(filter(str.isdigit, symbol))
        if len(cleaned) == 6:
            return cleaned
        elif len(cleaned) > 6:
            return cleaned[:6]
        else:
            return cleaned.zfill(6)  # 不足6位则补零
            
    def _clean_text(self, text: Any) -> str:
        """清洗文本数据"""
        if text is None:
            return ""
        return str(text).strip()
        
    def _clean_numeric(self, value: Any, is_integer: bool = False) -> float:
        """清洗数值数据"""
        if value is None:
            return None
            
        try:
            if is_integer:
                # 尝试转换为整数
                if isinstance(value, str):
                    # 移除逗号等分隔符
                    value = value.replace(',', '').replace(' ', '')
                return int(float(value))
            else:
                # 转换为浮点数
                if isinstance(value, str):
                    # 移除逗号等分隔符
                    value = value.replace(',', '').replace(' ', '')
                return round(float(value), 2)
        except (ValueError, TypeError):
            return None
            
    def _clean_date(self, date_value: Any) -> datetime:
        """清洗日期数据"""
        if date_value is None:
            return None
            
        if isinstance(date_value, datetime):
            return date_value
        elif isinstance(date_value, str):
            try:
                # 尝试不同的日期格式
                for fmt in ["%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y-%m-%d %H:%M:%S"]:
                    try:
                        return datetime.strptime(date_value, fmt)
                    except ValueError:
                        continue
                # 如果所有格式都不匹配，尝试智能解析
                return pd.to_datetime(date_value)
            except:
                return None
        elif isinstance(date_value, (int, float)):
            try:
                # 尝试作为时间戳
                return datetime.fromtimestamp(date_value)
            except:
                return None
        else:
            return None
            
    def _clean_limit_type(self, limit_type: Any) -> str:
        """清洗涨跌停类型"""
        if not limit_type:
            return ""
            
        limit_type = str(limit_type).lower().strip()
        if limit_type in ['up', 'limit_up', '涨停', 'up_limit']:
            return 'up'
        elif limit_type in ['down', 'limit_down', '跌停', 'down_limit']:
            return 'down'
        else:
            return ""
            
    def _validate_daily_data_item(self, item: Dict[str, Any]) -> bool:
        """验证单条日线数据项"""
        # 检查价格数据
        open_price = item.get('open')
        high_price = item.get('high')
        low_price = item.get('low')
        close_price = item.get('close')
        
        if any(p is None for p in [open_price, high_price, low_price, close_price]):
            return False
            
        # 验证价格关系
        if high_price < max(open_price, close_price) or high_price < low_price:
            return False
            
        if low_price > min(open_price, close_price) or low_price > high_price:
            return False
            
        # 验证涨跌幅
        change_percent = item.get('change_percent')
        if change_percent is not None:
            # 检查涨跌幅是否在合理范围内（考虑特殊情况如新股）
            if abs(change_percent) > 20.5:  # 考虑科创板、创业板20%涨跌幅限制
                return False
                
        return True
        
    def _validate_limit_data_item(self, item: Dict[str, Any]) -> bool:
        """验证单条涨跌停数据项"""
        # 检查必要字段
        if not all([
            item.get('symbol'),
            item.get('date'),
            item.get('limit_type'),
            item.get('limit_price'),
            item.get('close_price')
        ]):
            return False
            
        # 验证涨跌停类型
        limit_type = item['limit_type']
        if limit_type not in ['up', 'down']:
            return False
            
        # 验证价格数据
        limit_price = item['limit_price']
        close_price = item['close_price']
        
        if limit_type == 'up' and close_price < limit_price * 0.995:  # 考虑精度误差
            return False
            
        if limit_type == 'down' and close_price > limit_price * 1.005:  # 考虑精度误差
            return False
            
        # 验证涨跌幅
        change_percent = item.get('change_percent')
        if change_percent is not None:
            if (limit_type == 'up' and change_percent < 9.5) or \
               (limit_type == 'down' and change_percent > -9.5):
                return False
                
        return True
        
    def process(self, data: Any) -> Any:
        """通用处理方法，根据数据特征选择清洗方法"""
        if isinstance(data, list) and data:
            first_item = data[0]
            if all(k in first_item for k in ['symbol', 'name']) and 'close' not in first_item:
                return self.clean_stock_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'open', 'high', 'low', 'close']):
                return self.clean_daily_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'limit_type', 'limit_price']):
                return self.clean_limit_data(data)
            elif all(k in first_item for k in ['sector_code', 'sector_name']) or 'stock_count' in first_item:
                return self.clean_sector_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'main_net_inflow', 'small_net_inflow']):
                return self.clean_fund_flow_data(data)
            else:
                # 尝试智能识别
                return self._smart_clean(data)
        else:
            raise DataProcessingError("无法处理的数据格式")
            
    def _smart_clean(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """智能清洗方法"""
        # 根据数据特征判断类型
        sample = data[0] if data else {}
        
        # 检查是否包含股票基本信息
        if 'name' in sample and 'symbol' in sample and 'market' in sample:
            return self.clean_stock_data(data)
        # 检查是否包含日线数据特征
        elif all(k in sample for k in ['open', 'high', 'low', 'close']):
            return self.clean_daily_data(data)
        # 检查是否包含涨跌停特征
        elif 'limit_type' in sample and 'limit_price' in sample:
            return self.clean_limit_data(data)
        # 检查是否包含板块特征
        elif 'sector_name' in sample or 'stock_count' in sample:
            return self.clean_sector_data(data)
        # 检查是否包含资金流向特征
        elif 'main_net_inflow' in sample and 'small_net_inflow' in sample:
            return self.clean_fund_flow_data(data)
        else:
            # 无法识别，返回原始数据
            self.logger.warning("无法识别数据类型，返回原始数据")
            return data