"""
数据采集工具函数
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List
import re
import logging
import time
import requests
from functools import wraps


def retry(max_attempts: int = 3, delay: float = 1.0):
    """重试装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        time.sleep(delay * (2 ** attempt))  # 指数退避
                        continue
                    else:
                        raise e
            return last_exception
        return wrapper
    return decorator


def format_stock_symbol(symbol: str, market: str = None) -> str:
    """格式化股票代码"""
    if not symbol:
        return ""
        
    # 移除所有非数字字符
    cleaned_symbol = re.sub(r'\D', '', symbol)
    
    # 确保是6位数字
    if len(cleaned_symbol) < 6:
        cleaned_symbol = cleaned_symbol.zfill(6)
    elif len(cleaned_symbol) > 6:
        cleaned_symbol = cleaned_symbol[:6]
        
    # 根据市场前缀调整
    if market:
        if market.upper() == 'SH' and cleaned_symbol.startswith('6'):
            return cleaned_symbol
        elif market.upper() == 'SZ' and cleaned_symbol.startswith(('0', '3')):
            return cleaned_symbol
        elif market.upper() == 'BJ' and cleaned_symbol.startswith('8'):
            return cleaned_symbol
    
    return cleaned_symbol


def normalize_market_name(market: str) -> str:
    """标准化市场名称"""
    market_map = {
        'SH': 'SH',
        'SHH': 'SH',
        'SS': 'SH',
        'SZ': 'SZ',
        'SZH': 'SZ',
        'SZSE': 'SZ',
        'BJ': 'BJ',
        'BSE': 'BJ',
        'NEEQ': 'BJ',
    }
    
    normalized = market.upper() if market else ""
    return market_map.get(normalized, normalized)


def convert_date_format(date_input: Any, target_format: str = "%Y-%m-%d") -> str:
    """转换日期格式"""
    if isinstance(date_input, str):
        # 如果输入是字符串，尝试解析
        if len(date_input) == 8 and date_input.isdigit():  # YYYYMMDD格式
            parsed_date = datetime.strptime(date_input, "%Y%m%d")
        elif len(date_input) == 10 and '-' in date_input:  # YYYY-MM-DD格式
            parsed_date = datetime.strptime(date_input, "%Y-%m-%d")
        elif len(date_input) == 19 and ' ' in date_input:  # YYYY-MM-DD HH:MM:SS格式
            parsed_date = datetime.strptime(date_input, "%Y-%m-%d %H:%M:%S")
        else:
            raise ValueError(f"无法解析日期格式: {date_input}")
    elif isinstance(date_input, datetime):
        parsed_date = date_input
    elif isinstance(date_input, (int, float)):
        # 假设是时间戳
        parsed_date = datetime.fromtimestamp(date_input)
    else:
        raise ValueError(f"不支持的日期类型: {type(date_input)}")
        
    return parsed_date.strftime(target_format)


def calculate_change_percent(current: float, previous: float) -> float:
    """计算涨跌幅百分比"""
    if previous == 0:
        return 0.0
    return round(((current - previous) / previous) * 100, 2)


def is_trading_day(date: datetime) -> bool:
    """判断是否为交易日"""
    # 简化版本：周末不是交易日
    # 实际项目中应该查询交易日历
    return date.weekday() < 5  # 周一到周五


def get_recent_trading_day(reference_date: datetime = None) -> datetime:
    """获取最近的交易日"""
    if reference_date is None:
        reference_date = datetime.now()
        
    # 从给定日期开始向前查找最近的交易日
    current_date = reference_date.date()
    while not is_trading_day(datetime.combine(current_date, datetime.min.time())):
        current_date -= timedelta(days=1)
        
    return datetime.combine(current_date, datetime.min.time())


def merge_stock_data_lists(lists: List[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """合并多个股票数据列表，去除重复项"""
    merged_dict = {}
    
    for data_list in lists:
        for item in data_list:
            # 使用股票代码和日期作为唯一标识符
            key = f"{item.get('symbol', '')}_{convert_date_format(item.get('date', ''), '%Y%m%d')}"
            if key not in merged_dict:
                merged_dict[key] = item
                
    return list(merged_dict.values())


def filter_data_by_date_range(data: List[Dict[str, Any]], 
                             start_date: datetime, 
                             end_date: datetime) -> List[Dict[str, Any]]:
    """按日期范围过滤数据"""
    filtered_data = []
    
    for item in data:
        item_date = item.get('date')
        if isinstance(item_date, str):
            item_date = datetime.strptime(item_date, "%Y-%m-%d")
        elif not isinstance(item_date, datetime):
            continue  # 跳过无法解析的日期
            
        if start_date <= item_date <= end_date:
            filtered_data.append(item)
            
    return filtered_data


def aggregate_daily_data(daily_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """聚合日线数据"""
    if not daily_data:
        return {}
        
    # 提取数值字段进行聚合
    numeric_fields = ['open', 'high', 'low', 'close', 'volume', 'turnover', 'change_percent']
    
    aggregated = {}
    
    # 对于日期，使用最新的日期
    dates = [item.get('date') for item in daily_data if item.get('date')]
    if dates:
        aggregated['latest_date'] = max(dates)
        
    # 计算数值字段的统计值
    for field in numeric_fields:
        values = [item.get(field) for item in daily_data if item.get(field) is not None]
        if values:
            aggregated[f'{field}_sum'] = sum(values)
            aggregated[f'{field}_avg'] = sum(values) / len(values)
            aggregated[f'{field}_min'] = min(values)
            aggregated[f'{field}_max'] = max(values)
            aggregated[f'{field}_count'] = len(values)
            
    return aggregated


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """将列表分割成指定大小的块"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def safe_request(url: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None, timeout: int = 30) -> requests.Response:
    """安全的HTTP请求"""
    try:
        response = requests.get(url, headers=headers, params=params, timeout=timeout)
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        raise Exception(f"HTTP请求失败: {str(e)}")


def sanitize_filename(filename: str) -> str:
    """清理文件名"""
    # 替换非法字符
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 限制长度
    return sanitized[:255]


def batch_process(items: List[Any], processor_func, batch_size: int = 10, delay: float = 0.1) -> List[Any]:
    """批量处理数据"""
    results = []
    
    batches = chunk_list(items, batch_size)
    for batch in batches:
        batch_results = []
        for item in batch:
            try:
                result = processor_func(item)
                batch_results.append(result)
            except Exception as e:
                logging.error(f"处理项目时出错: {str(e)}, 项目: {item}")
                batch_results.append(None)
                
        results.extend(batch_results)
        time.sleep(delay)  # 避免请求过于频繁
        
    return results


def calculate_limit_price(pre_close: float, limit_type: str, limit_ratio: float = 0.1) -> float:
    """计算涨跌停价格"""
    if limit_type.lower() == 'up':
        return round(pre_close * (1 + limit_ratio), 2)
    elif limit_type.lower() == 'down':
        return round(pre_close * (1 - limit_ratio), 2)
    else:
        raise ValueError(f"无效的涨跌停类型: {limit_type}")