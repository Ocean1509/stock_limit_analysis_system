"""
数据验证器
"""
from datetime import datetime
from typing import Any, Dict, List
import pandas as pd
import numpy as np
import logging
from ..core.base_class import BaseValidator
from ..core.exceptions import ValidationError, InsufficientDataError


class DataValidator(BaseValidator):
    """数据验证器"""
    def __init__(self):
        super().__init__()
        
    def validate_stock_data(self, data: List[Dict[str, Any]]) -> bool:
        """验证股票数据"""
        if not data:
            raise InsufficientDataError("股票数据不能为空")
            
        required_fields = ['symbol', 'name', 'market']
        for item in data:
            for field in required_fields:
                if field not in item or item[field] is None:
                    raise ValidationError(f"股票数据缺少必需字段: {field}")
                    
            # 验证股票代码格式
            symbol = item['symbol']
            if not self._validate_symbol_format(symbol):
                raise ValidationError(f"股票代码格式无效: {symbol}")
                
        return True
        
    def validate_daily_data(self, data: List[Dict[str, Any]]) -> bool:
        """验证日线数据"""
        if not data:
            raise InsufficientDataError("日线数据不能为空")
            
        required_fields = ['symbol', 'date', 'open', 'high', 'low', 'close', 'volume']
        for item in data:
            for field in required_fields:
                if field not in item:
                    raise ValidationError(f"日线数据缺少必需字段: {field}")
                    
            # 验证日期格式
            date_val = item['date']
            if not isinstance(date_val, datetime) and not isinstance(date_val, str):
                raise ValidationError(f"日期格式无效: {date_val}")
                
            # 验证价格关系
            open_price = item['open']
            high_price = item['high']
            low_price = item['low']
            close_price = item['close']
            
            if not all(isinstance(p, (int, float)) and p >= 0 for p in [open_price, high_price, low_price, close_price]):
                raise ValidationError(f"价格数据必须是非负数值: OHLC={open_price}, {high_price}, {low_price}, {close_price}")
                
            if high_price < max(open_price, close_price) or high_price < low_price:
                raise ValidationError(f"最高价数据异常: high={high_price}, open={open_price}, close={close_price}, low={low_price}")
                
            if low_price > min(open_price, close_price) or low_price > high_price:
                raise ValidationError(f"最低价数据异常: low={low_price}, open={open_price}, close={close_price}, high={high_price}")
                
            # 验证成交量
            volume = item['volume']
            if not isinstance(volume, int) or volume < 0:
                raise ValidationError(f"成交量必须是非负整数: {volume}")
                
        return True
        
    def validate_limit_data(self, data: List[Dict[str, Any]]) -> bool:
        """验证涨跌停数据"""
        if not data:
            raise InsufficientDataError("涨跌停数据不能为空")
            
        required_fields = ['symbol', 'date', 'limit_type', 'limit_price', 'close_price']
        for item in data:
            for field in required_fields:
                if field not in item:
                    raise ValidationError(f"涨跌停数据缺少必需字段: {field}")
                    
            # 验证涨跌停类型
            limit_type = item['limit_type']
            if limit_type not in ['up', 'down']:
                raise ValidationError(f"涨跌停类型无效: {limit_type}，应为 'up' 或 'down'")
                
            # 验证价格数据
            limit_price = item['limit_price']
            close_price = item['close_price']
            
            if not all(isinstance(p, (int, float)) for p in [limit_price, close_price]):
                raise ValidationError(f"价格数据必须是数值: limit_price={limit_price}, close_price={close_price}")
                
            if limit_type == 'up' and close_price < limit_price * 0.995:  # 考虑精度误差
                raise ValidationError(f"涨停数据异常: close_price={close_price} 远小于 limit_price={limit_price}")
                
            if limit_type == 'down' and close_price > limit_price * 1.005:  # 考虑精度误差
                raise ValidationError(f"跌停数据异常: close_price={close_price} 远大于 limit_price={limit_price}")
                
        return True
        
    def validate_sector_data(self, data: List[Dict[str, Any]]) -> bool:
        """验证板块数据"""
        if not data:
            raise InsufficientDataError("板块数据不能为空")
            
        required_fields = ['sector_code', 'sector_name', 'avg_change']
        for item in data:
            for field in required_fields:
                if field not in item:
                    raise ValidationError(f"板块数据缺少必需字段: {field}")
                    
        return True
        
    def validate_fund_flow_data(self, data: List[Dict[str, Any]]) -> bool:
        """验证资金流向数据"""
        if not data:
            raise InsufficientDataError("资金流向数据不能为空")
            
        required_fields = ['symbol', 'date', 'main_net_inflow', 'small_net_inflow', 'big_net_inflow']
        for item in data:
            for field in required_fields:
                if field not in item:
                    raise ValidationError(f"资金流向数据缺少必需字段: {field}")
                    
        return True
        
    def _validate_symbol_format(self, symbol: str) -> bool:
        """验证股票代码格式"""
        if not symbol or not isinstance(symbol, str):
            return False
            
        # 检查长度
        if len(symbol) != 6:
            return False
            
        # 检查是否全为数字
        if not symbol.isdigit():
            return False
            
        # 检查开头数字
        if symbol.startswith('00') or symbol.startswith('30'):  # 深圳A股
            return True
        elif symbol.startswith('60') or symbol.startswith('68'):  # 上海A股
            return True
        elif symbol.startswith('8'):  # 北交所
            return True
        else:
            return False
            
    def validate_date_range(self, start_date: datetime, end_date: datetime) -> bool:
        """验证日期范围"""
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            raise ValidationError("日期必须是datetime对象")
            
        if start_date > end_date:
            raise ValidationError(f"开始日期({start_date})不能晚于结束日期({end_date})")
            
        # 检查日期是否过于久远或未来
        now = datetime.now()
        if start_date > now:
            raise ValidationError("开始日期不能是未来日期")
            
        return True
        
    def validate_data_completeness(self, data: List[Dict[str, Any]], required_fields: List[str]) -> Dict[str, List[str]]:
        """验证数据完整性，返回缺失字段的统计"""
        missing_fields = {}
        for i, item in enumerate(data):
            missing = []
            for field in required_fields:
                if field not in item or item[field] is None:
                    missing.append(field)
            if missing:
                missing_fields[f"record_{i}"] = missing
                
        if missing_fields:
            raise ValidationError(f"数据中存在缺失字段: {missing_fields}")
            
        return missing_fields
        
    def validate_data_consistency(self, data: List[Dict[str, Any]], key_field: str) -> bool:
        """验证数据一致性，确保关键字段值一致"""
        if not data:
            return True
            
        first_value = data[0].get(key_field)
        for item in data:
            if item.get(key_field) != first_value:
                raise ValidationError(f"数据中{key_field}字段值不一致: {first_value} vs {item.get(key_field)}")
                
        return True
        
    def validate(self, data: Any) -> bool:
        """通用验证方法，根据数据类型自动选择验证方法"""
        if isinstance(data, list) and data:
            # 尝试推断数据类型并使用相应的验证方法
            first_item = data[0]
            if all(k in first_item for k in ['symbol', 'name', 'market']):
                return self.validate_stock_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'open', 'high', 'low', 'close', 'volume']):
                return self.validate_daily_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'limit_type', 'limit_price', 'close_price']):
                return self.validate_limit_data(data)
            elif all(k in first_item for k in ['sector_code', 'sector_name', 'avg_change']):
                return self.validate_sector_data(data)
            elif all(k in first_item for k in ['symbol', 'date', 'main_net_inflow', 'small_net_inflow', 'big_net_inflow']):
                return self.validate_fund_flow_data(data)
            else:
                raise ValidationError("无法识别的数据类型，无法进行验证")
        else:
            raise InsufficientDataError("数据为空或格式不正确")


class DataQualityChecker:
    """数据质量检查器"""
    def __init__(self):
        self.validator = DataValidator()
        
    def check_duplicates(self, data: List[Dict[str, Any]], key_field: str) -> List[int]:
        """检查重复数据"""
        seen = set()
        duplicates = []
        for i, item in enumerate(data):
            key_value = item.get(key_field)
            if key_value in seen:
                duplicates.append(i)
            else:
                seen.add(key_value)
        return duplicates
        
    def check_outliers(self, data: List[Dict[str, Any]], field: str, threshold: float = 3.0) -> List[int]:
        """检查异常值"""
        values = [item[field] for item in data if field in item and isinstance(item[field], (int, float))]
        if len(values) < 2:
            return []
            
        mean_val = np.mean(values)
        std_val = np.std(values)
        if std_val == 0:
            return []
            
        outliers = []
        for i, item in enumerate(data):
            if field in item and isinstance(item[field], (int, float)):
                z_score = abs((item[field] - mean_val) / std_val)
                if z_score > threshold:
                    outliers.append(i)
                    
        return outliers
        
    def check_missing_values(self, data: List[Dict[str, Any]], fields: List[str] = None) -> Dict[int, List[str]]:
        """检查缺失值"""
        if fields is None:
            # 使用第一个数据项的所有键
            if data:
                fields = list(data[0].keys())
            else:
                return {}
                
        missing_values = {}
        for i, item in enumerate(data):
            missing = []
            for field in fields:
                if field not in item or item[field] is None:
                    missing.append(field)
            if missing:
                missing_values[i] = missing
                
        return missing_values