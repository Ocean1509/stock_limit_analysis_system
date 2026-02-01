"""
采集调度器
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List
import logging
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from ..core.base_class import BaseService
from .collector import DataCollector


class DataCollectionScheduler(BaseService):
    """数据采集调度器"""
    def __init__(self):
        super().__init__()
        self.scheduler = AsyncIOScheduler()
        self.collectors: List[DataCollector] = []
        self.is_running = False
        
    def add_collector(self, collector: DataCollector):
        """添加数据采集器"""
        self.collectors.append(collector)
        
    def remove_collector(self, collector: DataCollector):
        """移除数据采集器"""
        if collector in self.collectors:
            self.collectors.remove(collector)
            
    async def collect_daily_data(self):
        """采集日线数据"""
        self.logger.info("开始采集日线数据...")
        try:
            today = datetime.now().date()
            yesterday = today - timedelta(days=1)
            
            for collector in self.collectors:
                if collector.test_connection():
                    # 获取所有股票列表
                    stock_list = collector.fetch_stock_list()
                    
                    # 对每只股票采集数据
                    for stock in stock_list[:10]:  # 示例：仅采集前10只股票的数据
                        symbol = stock.get('symbol')
                        try:
                            daily_data = collector.fetch_daily_data(
                                symbol, 
                                yesterday, 
                                today
                            )
                            self.logger.info(f"成功采集 {symbol} 的日线数据，共 {len(daily_data)} 条记录")
                        except Exception as e:
                            self.logger.error(f"采集 {symbol} 的日线数据失败: {str(e)}")
                            
        except Exception as e:
            self.logger.error(f"采集日线数据过程中发生错误: {str(e)}")
            
    async def collect_limit_data(self):
        """采集涨跌停数据"""
        self.logger.info("开始采集涨跌停数据...")
        try:
            today = datetime.now().date()
            yesterday = today - timedelta(days=1)
            
            for collector in self.collectors:
                if collector.test_connection():
                    # 获取所有股票列表
                    stock_list = collector.fetch_stock_list()
                    
                    # 对每只股票采集涨跌停数据
                    for stock in stock_list[:10]:  # 示例：仅采集前10只股票的数据
                        symbol = stock.get('symbol')
                        try:
                            limit_data = collector.fetch_limit_data(
                                symbol,
                                yesterday,
                                today
                            )
                            if limit_data:
                                self.logger.info(f"发现 {symbol} 涨跌停数据，共 {len(limit_data)} 条记录")
                            else:
                                self.logger.debug(f"{symbol} 无涨跌停数据")
                        except Exception as e:
                            self.logger.error(f"采集 {symbol} 的涨跌停数据失败: {str(e)}")
                            
        except Exception as e:
            self.logger.error(f"采集涨跌停数据过程中发生错误: {str(e)}")
            
    async def collect_sector_data(self):
        """采集板块数据"""
        self.logger.info("开始采集板块数据...")
        try:
            today = datetime.now().date()
            
            for collector in self.collectors:
                if collector.test_connection():
                    try:
                        sector_data = collector.fetch_sector_data(today)
                        self.logger.info(f"成功采集板块数据，共 {len(sector_data)} 条记录")
                    except Exception as e:
                        self.logger.error(f"采集板块数据失败: {str(e)}")
                        
        except Exception as e:
            self.logger.error(f"采集板块数据过程中发生错误: {str(e)}")
            
    async def collect_fund_flow(self):
        """采集资金流向数据"""
        self.logger.info("开始采集资金流向数据...")
        try:
            today = datetime.now().date()
            yesterday = today - timedelta(days=1)
            
            for collector in self.collectors:
                if collector.test_connection():
                    # 获取所有股票列表
                    stock_list = collector.fetch_stock_list()
                    
                    # 对每只股票采集资金流向数据
                    for stock in stock_list[:10]:  # 示例：仅采集前10只股票的数据
                        symbol = stock.get('symbol')
                        try:
                            fund_flow_data = collector.fetch_fund_flow(
                                symbol,
                                yesterday,
                                today
                            )
                            if fund_flow_data:
                                self.logger.info(f"成功采集 {symbol} 的资金流向数据，共 {len(fund_flow_data)} 条记录")
                        except Exception as e:
                            self.logger.error(f"采集 {symbol} 的资金流向数据失败: {str(e)}")
                            
        except Exception as e:
            self.logger.error(f"采集资金流向数据过程中发生错误: {str(e)}")
            
    def schedule_jobs(self):
        """调度定时任务"""
        # 每个交易日的上午9:30采集一次日线数据
        self.scheduler.add_job(
            self.collect_daily_data,
            CronTrigger.from_crontab('30 9 * * 1-5'),  # 周一到周五上午9:30
            id='collect_daily_data'
        )
        
        # 每个交易日的下午4:00采集一次涨跌停数据
        self.scheduler.add_job(
            self.collect_limit_data,
            CronTrigger.from_crontab('0 16 * * 1-5'),  # 周一到周五下午4:00
            id='collect_limit_data'
        )
        
        # 每个交易日的下午5:00采集板块数据
        self.scheduler.add_job(
            self.collect_sector_data,
            CronTrigger.from_crontab('0 17 * * 1-5'),  # 周一到周五下午5:00
            id='collect_sector_data'
        )
        
        # 每个交易日的下午4:30采集资金流向数据
        self.scheduler.add_job(
            self.collect_fund_flow,
            CronTrigger.from_crontab('30 16 * * 1-5'),  # 周一到周五下午4:30
            id='collect_fund_flow'
        )
        
        self.logger.info("已添加定时任务")
        
    def start(self):
        """启动调度器"""
        if not self.is_running:
            self.schedule_jobs()
            self.scheduler.start()
            self.is_running = True
            self.logger.info("数据采集调度器已启动")
            
    def stop(self):
        """停止调度器"""
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            self.logger.info("数据采集调度器已停止")
            
    async def execute(self, job_name: str = None):
        """立即执行指定任务或全部任务"""
        if job_name:
            if job_name == 'daily':
                await self.collect_daily_data()
            elif job_name == 'limit':
                await self.collect_limit_data()
            elif job_name == 'sector':
                await self.collect_sector_data()
            elif job_name == 'fund_flow':
                await self.collect_fund_flow()
            else:
                raise ValueError(f"未知的任务名称: {job_name}")
        else:
            # 执行所有任务
            await asyncio.gather(
                self.collect_daily_data(),
                self.collect_limit_data(),
                self.collect_sector_data(),
                self.collect_fund_flow()
            )


class RealTimeDataScheduler(BaseService):
    """实时数据采集调度器"""
    def __init__(self):
        super().__init__()
        self.scheduler = AsyncIOScheduler()
        self.collectors: List[DataCollector] = []
        self.is_running = False
        
    def add_collector(self, collector: DataCollector):
        """添加数据采集器"""
        self.collectors.append(collector)
        
    async def collect_real_time_data(self):
        """采集实时数据"""
        self.logger.info("开始采集实时数据...")
        try:
            # 实时数据采集逻辑
            for collector in self.collectors:
                if collector.test_connection():
                    # 获取实时行情数据
                    stock_list = collector.fetch_stock_list()
                    self.logger.info(f"成功获取 {len(stock_list)} 只股票的实时数据")
                    
        except Exception as e:
            self.logger.error(f"采集实时数据过程中发生错误: {str(e)}")
            
    def schedule_real_time_jobs(self):
        """调度实时数据采集任务"""
        # 每分钟采集一次实时数据
        self.scheduler.add_job(
            self.collect_real_time_data,
            CronTrigger(second='*/30'),  # 每30秒采集一次
            id='collect_real_time_data'
        )
        
        self.logger.info("已添加实时数据采集任务")
        
    def start(self):
        """启动实时调度器"""
        if not self.is_running:
            self.schedule_real_time_jobs()
            self.scheduler.start()
            self.is_running = True
            self.logger.info("实时数据采集调度器已启动")
            
    def stop(self):
        """停止实时调度器"""
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            self.logger.info("实时数据采集调度器已停止")
            
    async def execute(self, *args, **kwargs) -> Any:
        """执行服务"""
        await self.collect_real_time_data()