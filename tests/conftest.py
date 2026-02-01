"""
Pytest配置文件
"""
import pytest
import asyncio
from typing import Generator
from unittest.mock import AsyncMock, Mock
from src.config.settings import settings


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环fixture"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_settings():
    """模拟设置"""
    settings_mock = Mock()
    settings_mock.database_url = "sqlite:///./test.db"
    settings_mock.redis_url = "redis://localhost:6379/0"
    settings_mock.debug = True
    return settings_mock


@pytest.fixture
def mock_data_collector():
    """模拟数据采集器"""
    mock = AsyncMock()
    mock.fetch_stock_list.return_value = [
        {"symbol": "000001", "name": "平安银行", "market": "SZ"}
    ]
    mock.fetch_daily_data.return_value = [
        {
            "symbol": "000001",
            "date": "2023-01-01",
            "open": 10.0,
            "high": 11.0,
            "low": 9.5,
            "close": 10.5,
            "volume": 1000000,
            "turnover": 10500000.0
        }
    ]
    return mock


@pytest.fixture
def sample_stock_data():
    """样本股票数据"""
    return [
        {
            "symbol": "000001",
            "name": "平安银行",
            "market": "SZ",
            "price": 15.25,
            "change_percent": 2.34,
            "volume": 12345678
        },
        {
            "symbol": "600000",
            "name": "浦发银行",
            "market": "SH",
            "price": 8.50,
            "change_percent": -1.20,
            "volume": 9876543
        }
    ]


@pytest.fixture
def sample_daily_data():
    """样本日线数据"""
    return [
        {
            "symbol": "000001",
            "date": "2023-01-01",
            "open": 10.0,
            "high": 11.0,
            "low": 9.5,
            "close": 10.5,
            "volume": 1000000,
            "turnover": 10500000.0,
            "change_percent": 5.0
        },
        {
            "symbol": "000001",
            "date": "2023-01-02",
            "open": 10.5,
            "high": 11.5,
            "low": 10.2,
            "close": 11.0,
            "volume": 1200000,
            "turnover": 13000000.0,
            "change_percent": 4.76
        }
    ]


@pytest.fixture
def sample_limit_data():
    """样本涨跌停数据"""
    return [
        {
            "symbol": "000001",
            "date": "2023-01-01",
            "limit_type": "up",
            "limit_price": 11.0,
            "close_price": 11.0,
            "change_percent": 10.0,
            "volume": 1500000,
            "turnover": 16500000.0
        }
    ]