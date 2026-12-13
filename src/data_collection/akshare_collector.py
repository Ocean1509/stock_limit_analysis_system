"""
AKShare数据采集器
"""
from datetime import datetime
from typing import Any, Dict, List
import akshare as ak
import pandas as pd
import logging
from .collector import DataCollector
from ..core.exceptions import DataCollectionError, InvalidSymbolError

# 数据库相关导入
from sqlalchemy.orm import sessionmaker
from ..database.db_connection import DatabaseManager
from ..database.models import StockLimitCombinedData, StockLimitUpData, StockLimitDownData, StockBasicInfo
from ..database.stock_limit_service import StockLimitDataService


class AkShareCollector(DataCollector):
    """AKShare数据采集器"""
    def __init__(self):
        super().__init__("AkShare Collector", "基于AKShare的数据采集器")
        self.supported_markets = ["SH", "SZ"]
        # 初始化数据库管理器
        self.db_manager = DatabaseManager()
        
    def initialize(self) -> bool:
        """初始化AKShare"""
        try:
            # 验证AKShare是否可用
            # 获取000001作为测试
            stock_bid_ask_em_df = ak.stock_bid_ask_em(symbol="000001")
            self.is_initialized = len(stock_bid_ask_em_df) > 0
            return self.is_initialized
        except Exception as e:
            self.logger.error(f"AKShare初始化失败: {str(e)}")
            return False
            
    def fetch_stock_list(self) -> List[Dict[str, Any]]:
        """获取股票列表"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            stock_list_df = ak.stock_zh_a_spot_em()
            stock_list = []
            
            for _, row in stock_list_df.iterrows():
                stock_info = {
                    'symbol': row.get('代码', ''),
                    'name': row.get('名称', ''),
                    'market': row.get('代码', '')[:2],  # 根据代码前缀判断市场
                    'price': row.get('最新价', 0),
                    'change_percent': row.get('涨跌幅', 0),
                    'volume': row.get('成交量', 0),
                    'turnover': row.get('成交额', 0),
                    'date': datetime.now().strftime('%Y-%m-%d'),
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
                
            # 根据股票代码确定市场
            if symbol.startswith(('00', '30')):
                market = 'sz'
            elif symbol.startswith('60'):
                market = 'sh'
            elif symbol.startswith('8'):
                market = 'bj'
            else:
                raise InvalidSymbolError(symbol)
                
            # 获取历史数据
            # 确保日期格式正确
            start_date_str = start_date.strftime("%Y%m%d") if isinstance(start_date, datetime) else str(start_date)
            end_date_str = end_date.strftime("%Y%m%d") if isinstance(end_date, datetime) else str(end_date)
            
            stock_hist_df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date_str,
                end_date=end_date_str,
                adjust=""
            )
            
            daily_data = []
            if not stock_hist_df.empty:
                for _, row in stock_hist_df.iterrows():
                    # 确保日期是字符串格式
                    date_str = str(row['日期'])
                    daily_record = {
                        'symbol': symbol,
                        'date': datetime.strptime(date_str, "%Y-%m-%d"),
                        'open': float(row['开盘']) if pd.notna(row['开盘']) else 0.0,
                        'high': float(row['最高']) if pd.notna(row['最高']) else 0.0,
                        'low': float(row['最低']) if pd.notna(row['最低']) else 0.0,
                        'close': float(row['收盘']) if pd.notna(row['收盘']) else 0.0,
                        'volume': int(float(row['成交量'])) if pd.notna(row['成交量']) else 0,
                        'turnover': float(row['成交额']) if pd.notna(row['成交额']) else 0.0,
                        'amplitude': float(row['振幅']) if pd.notna(row['振幅']) else 0.0,
                        'change_percent': float(row['涨跌幅']) if pd.notna(row['涨跌幅']) else 0.0,
                    }
                    daily_data.append(daily_record)
                
            return daily_data
        except Exception as e:
            raise DataCollectionError(f"获取日线数据失败: {str(e)}")
            
    # 获取股票涨跌停数据
    def fetch_limit_data(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取涨跌停数据 - 使用AKShare专门的涨停板池接口"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 将日期参数转换为AKShare所需的格式
            # AKShare的涨停板池接口通常只需要一个日期参数，我们使用start_date
            date_str = start_date.strftime("%Y%m%d")
            
            # 使用AKShare专门的涨停板池接口获取数据
            zt_pool_df = ak.stock_zt_pool_em(date=date_str)
            
            limit_data = []
            
            if not zt_pool_df.empty:
                for _, row in zt_pool_df.iterrows():
                    stock_symbol = row.get('代码', '')
                    
                    # 如果指定了特定股票代码，则只返回匹配的数据
                    if symbol and stock_symbol != symbol:
                        continue
                    limit_record = {
                        'symbol': stock_symbol,
                        'name': row.get('名称', ''),
                        'date': start_date,  # 使用传入的日期
                        'close': float(row.get('最新价', 0)) if pd.notna(row.get('最新价', 0)) else 0.0,
                        'change_percent': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅', 0)) else 0.0,
                        'turnover': float(row.get('成交额', 0)) if pd.notna(row.get('成交额', 0)) else 0.0,
                        # 成交量接口没有数据
                        'volume': int(float(row.get('成交量', 0))) if pd.notna(row.get('成交量', 0)) else 0,
                        'limit_type': 'up',  # 涨停板池中都是涨停股票
                        'limit_reason': row.get('涨停原因', ''),
                        'zt_board_num': int(row.get('连板数', 0)) if pd.notna(row.get('连板数', 0)) else 0,
                        'first_limit_time': row.get('首次封板时间', ''),
                        'last_limit_time': row.get('最后封板时间', ''),
                        'open_times': int(row.get('炸板次数', 0)) if pd.notna(row.get('炸板次数', 0)) else 0,
                        'limit_ratio': float(row.get('涨停开板率', 0)) if pd.notna(row.get('涨停开板率', 0)) else 0.0,
                    }

                    limit_data.append(limit_record)
            
            # 尝试获取跌停板池数据 - 使用专门的跌停股票池接口
            dt_pool_df = None
            try:
                # 优先使用 stock_zt_pool_dtgc_em 接口（跌停股票池）
                if hasattr(ak, 'stock_zt_pool_dtgc_em'):
                    dt_pool_df = ak.stock_zt_pool_dtgc_em(date=date_str)
                    
                    if not dt_pool_df.empty:
                        self.logger.info(f"从东财跌停股票池获取到 {len(dt_pool_df)} 条跌停数据")
                        for _, row in dt_pool_df.iterrows():
                            stock_symbol = row.get('代码', '')
                            
                            # 如果指定了特定股票代码，则只返回匹配的数据
                            if symbol and stock_symbol != symbol:
                                continue
                                
                            limit_record = {
                                'symbol': stock_symbol,
                                'name': row.get('名称', ''),
                                'date': start_date,  # 使用传入的日期
                                'close': float(row.get('最新价', 0)) if pd.notna(row.get('最新价', 0)) else 0.0,
                                'change_percent': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅', 0)) else 0.0,
                                'turnover': float(row.get('成交额', 0)) if pd.notna(row.get('成交额', 0)) else 0.0,
                                'volume': int(float(row.get('成交量', 0))) if pd.notna(row.get('成交量', 0)) else 0,
                                'limit_type': 'down',  # 跌停股票池中都是跌停股票
                                'limit_reason': row.get('涨停原因', '') if '涨停原因' in row.index else '达到跌停板限制',
                                'dt_board_num': int(row.get('连板数', 0)) if pd.notna(row.get('连板数', 0)) else 0,
                            }
                            limit_data.append(limit_record)
                    else:
                        self.logger.warning(f"东财跌停股票池接口返回空数据，尝试备选方案")
                        # 尝试备选接口 stock_dt_pool_em
                        try:
                            if hasattr(ak, 'stock_dt_pool_em'):
                                dt_pool_df_backup = ak.stock_dt_pool_em(date=date_str)
                                if not dt_pool_df_backup.empty:
                                    self.logger.info(f"从备选跌停板池获取到 {len(dt_pool_df_backup)} 条跌停数据")
                                    for _, row in dt_pool_df_backup.iterrows():
                                        stock_symbol = row.get('代码', '')
                                        
                                        # 如果指定了特定股票代码，则只返回匹配的数据
                                        if symbol and stock_symbol != symbol:
                                            continue
                                            
                                        limit_record = {
                                            'symbol': stock_symbol,
                                            'name': row.get('名称', ''),
                                            'date': start_date,  # 使用传入的日期
                                            'close': float(row.get('最新价', 0)) if pd.notna(row.get('最新价', 0)) else 0.0,
                                            'change_percent': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅', 0)) else 0.0,
                                            'turnover': float(row.get('成交额', 0)) if pd.notna(row.get('成交额', 0)) else 0.0,
                                            'volume': int(float(row.get('成交量', 0))) if pd.notna(row.get('成交量', 0)) else 0,
                                            'limit_type': 'down',  # 跌停板池中都是跌停股票
                                            'limit_reason': '达到跌停板限制',
                                            'dt_board_num': int(row.get('连板数', 0)) if pd.notna(row.get('连板数', 0)) else 0,
                                        }
                                        limit_data.append(limit_record)
                                else:
                                    # 尝试通过其他方式获取跌停数据
                                    try:
                                        # 尝试使用沪深A股实时行情获取可能的跌停股票
                                        stock_zh_a_spot_df = ak.stock_zh_a_spot_em()
                                        if not stock_zh_a_spot_df.empty:
                                            # 筛选可能跌停的股票（根据涨跌幅判断）
                                            # 对于主板股票，跌停通常是-10%，对于科创板和创业板，跌停是-20%
                                            # 为了更准确，我们使用略低于理论跌停幅度的阈值
                                            limit_down_stocks_main = stock_zh_a_spot_df[
                                                (stock_zh_a_spot_df['涨跌幅'] <= -9.4) &  # 略微放宽标准以捕捉接近跌停的股票
                                                (stock_zh_a_spot_df['涨跌幅'] >= -10.0)      # 主板跌停标准
                                            ]

                                            # 对于科创板和创业板的-20%跌停
                                            limit_down_stocks_20 = stock_zh_a_spot_df[
                                                (stock_zh_a_spot_df['涨跌幅'] <= -19.4) &
                                                (stock_zh_a_spot_df['涨跌幅'] >= -20.0)
                                            ]

                                            # 合并跌停股票
                                            all_limit_down_stocks = pd.concat([limit_down_stocks_main, limit_down_stocks_20]).drop_duplicates()

                                            if not all_limit_down_stocks.empty:
                                                self.logger.info(f"通过备选方案发现 {len(all_limit_down_stocks)} 可能的跌停股票")
                                                for _, row in all_limit_down_stocks.iterrows():
                                                    stock_symbol = row.get('代码', '')

                                                    # 如果指定了特定股票代码，则只返回匹配的数据
                                                    if symbol and stock_symbol != symbol:
                                                        continue

                                                    limit_record = {
                                                        'symbol': stock_symbol,
                                                        'name': row.get('名称', ''),
                                                        'date': start_date,
                                                        'close': float(row.get('最新价', 0)) if pd.notna(row.get('最新价', 0)) else 0.0,
                                                        'change_percent': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅', 0)) else 0.0,
                                                        'turnover': float(row.get('成交额', 0)) if pd.notna(row.get('成交额', 0)) else 0.0,
                                                        'volume': int(float(row.get('成交量', 0))) if pd.notna(row.get('成交量', 0)) else 0,
                                                        'limit_type': 'down',
                                                        'limit_reason': '达到跌停板限制(备选数据源)',
                                                        'dt_board_num': 1,  # 默认值
                                                    }
                                                    limit_data.append(limit_record)
                                            else:
                                                self.logger.info("备选方案未发现明显的跌停股票")
                                    except Exception as backup_e2:
                                        self.logger.warning(f"备选方案失败: {str(backup_e2)}")
                        except Exception as backup_e:
                            self.logger.warning(f"备选跌停池接口也失败: {str(backup_e)}")
                else:
                    self.logger.warning("AKShare中未找到跌停股票池接口，尝试备选方案")
                    # 尝试 stock_dt_pool_em 接口
                    if hasattr(ak, 'stock_dt_pool_em'):
                        try:
                            dt_pool_df_backup = ak.stock_dt_pool_em(date=date_str)
                            if not dt_pool_df_backup.empty:
                                self.logger.info(f"从备选跌停板池获取到 {len(dt_pool_df_backup)} 条跌停数据")
                                for _, row in dt_pool_df_backup.iterrows():
                                    stock_symbol = row.get('代码', '')
                                    
                                    # 如果指定了特定股票代码，则只返回匹配的数据
                                    if symbol and stock_symbol != symbol:
                                        continue
                                        
                                    limit_record = {
                                        'symbol': stock_symbol,
                                        'name': row.get('名称', ''),
                                        'date': start_date,  # 使用传入的日期
                                        'close': float(row.get('最新价', 0)) if pd.notna(row.get('最新价', 0)) else 0.0,
                                        'change_percent': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅', 0)) else 0.0,
                                        'turnover': float(row.get('成交额', 0)) if pd.notna(row.get('成交额', 0)) else 0.0,
                                        'volume': int(float(row.get('成交量', 0))) if pd.notna(row.get('成交量', 0)) else 0,
                                        'limit_type': 'down',  # 跌停板池中都是跌停股票
                                        'limit_reason': '达到跌停板限制',
                                        'dt_board_num': int(row.get('连板数', 0)) if pd.notna(row.get('连板数', 0)) else 0,
                                    }
                                    limit_data.append(limit_record)
                        except Exception as e_backup:
                            self.logger.warning(f"备选跌停池接口调用失败: {str(e_backup)}")
            except Exception as e:
                self.logger.warning(f"东财跌停股票池接口调用失败: {str(e)}，尝试备选方案")
                # 记录错误但继续执行
            
            # 将获取的数据存储到数据库
            self.store_limit_data_to_db(limit_data)
                    
            return limit_data
        except Exception as e:
            raise DataCollectionError(f"获取涨跌停数据失败: {str(e)}")
    # 股票涨跌停数据存储
    def store_limit_data_to_db(self, limit_data: List[Dict[str, Any]]) -> bool:
        """将涨跌停数据存储到数据库"""
        try:
            with self.db_manager.get_session() as session:
                service = StockLimitDataService(session)
                
                # 准备数据列表用于批量插入
                up_data_list = []
                down_data_list = []
                combined_data_list = []
                
                for data in limit_data:
                    # 根据涨跌停类型分类数据
                    if data.get('limit_type') == 'up':
                        # 准备涨停数据
                        up_record = {
                            'date': data.get('date'),
                            'symbol': data.get('symbol'),
                            'name': data.get('name'),
                            'close_price': data.get('close'),
                            'change_percent': data.get('change_percent'),
                            'turnover': data.get('turnover'),
                            'volume': data.get('volume'),
                            'reason': data.get('limit_reason'),
                            'zt_board_num': data.get('zt_board_num', 1),  # 这个字段仍用于从API获取数据，但只用于映射到continuous_limit_days
                            'first_limit_time': data.get('first_limit_time'),
                            'last_limit_time': data.get('last_limit_time'),
                            'open_times': data.get('open_times', 0),
                            'limit_ratio': data.get('limit_ratio'),
                            'market_type': data.get('symbol', '')[:2].upper() if data.get('symbol', '')[:2] in ['00', '30', '60', '83'] else 'SZ',
                        }
                        
                        # 如果股票代码以00, 30开头，则为SZ市场；以60开头为SH市场；以83开头为BJ市场
                        if data.get('symbol', '').startswith(('00', '30')):
                            up_record['market_type'] = 'SZ'
                        elif data.get('symbol', '').startswith('60'):
                            up_record['market_type'] = 'SH'
                        elif data.get('symbol', '').startswith('8'):
                            up_record['market_type'] = 'BJ'
                            
                        up_data_list.append(up_record)
                        
                        # 同时添加到综合表
                        combined_record = up_record.copy()
                        combined_data_list.append(combined_record)
                        
                    elif data.get('limit_type') == 'down':
                        # 准备跌停数据
                        down_record = {
                            'date': data.get('date'),
                            'symbol': data.get('symbol'),
                            'name': data.get('name'),
                            'close_price': data.get('close'),
                            'change_percent': data.get('change_percent'),
                            'turnover': data.get('turnover'),
                            'volume': data.get('volume'),
                            'reason': data.get('limit_reason'),
                            'dt_board_num': data.get('dt_board_num', 1),  # 注意：这里使用dt_board_num
                            'first_limit_time': data.get('first_limit_time'),
                            'last_limit_time': data.get('last_limit_time'),
                            'open_times': data.get('open_times', 0),
                            'market_type': data.get('symbol', '')[:2].upper() if data.get('symbol', '')[:2] in ['00', '30', '60', '83'] else 'SZ',
                        }
                        
                        # 设置市场类型
                        if data.get('symbol', '').startswith(('00', '30')):
                            down_record['market_type'] = 'SZ'
                        elif data.get('symbol', '').startswith('60'):
                            down_record['market_type'] = 'SH'
                        elif data.get('symbol', '').startswith('8'):
                            down_record['market_type'] = 'BJ'
                            
                        down_data_list.append(down_record)
                        
                        # 同时添加到综合表
                        combined_record = down_record.copy()
                        combined_data_list.append(combined_record)
                
                # 分别存储涨停和跌停数据
                success = True
                
                if up_data_list:
                    success &= service.save_limit_data_batch(up_data_list, 'UP')
                
                if down_data_list:
                    success &= service.save_limit_data_batch(down_data_list, 'DOWN')
                
                # 对于每只股票，也更新股票基本信息表
                stock_info_updates = []
                for data in limit_data:
                    stock_info = {
                        'stock_code': data.get('symbol'),
                        'stock_name': data.get('name'),
                        'market_type': data.get('symbol', '')[:2].upper() if data.get('symbol', '')[:2] in ['00', '30', '60', '83'] else 'SZ',
                    }
                    
                    # 设置市场类型
                    if data.get('symbol', '').startswith(('00', '30')):
                        stock_info['market_type'] = 'SZ'
                    elif data.get('symbol', '').startswith('60'):
                        stock_info['market_type'] = 'SH'
                    elif data.get('symbol', '').startswith('8'):
                        stock_info['market_type'] = 'BJ'
                        
                    stock_info_updates.append(stock_info)
                
                if stock_info_updates:
                    for stock_info in stock_info_updates:
                        service.save_stock_basic_info(stock_info)
                
                return success
                
        except Exception as e:
            self.logger.error(f"存储涨跌停数据到数据库失败: {str(e)}")
            return False

    # 行业板块
    def get_all_industry_sectors(self) -> List[Dict]:
        """
        获取所有行业板块
        
        Returns:
            List[Dict]: 行业板块列表，每个元素包含板块代码、名称等信息
        """
        try:
            # 尝试使用同花顺行业板块汇总接口（这个接口提供更丰富的数据，且更稳定）
            from datetime import datetime  # 确保datetime可用
            industry_df = ak.stock_board_industry_summary_ths()
            
            if not industry_df.empty:
                result = []
                current_date = datetime.now().strftime('%Y-%m-%d')  # 预先生成日期字符串
                for _, row in industry_df.iterrows():
                    sector_info = {
                        '序号': row.get('序号', 0),
                        '板块': row.get('板块', ''),
                        '涨跌幅': row.get('涨跌幅', 0.0),
                        '总成交量': row.get('总成交量', 0.0),
                        '总成交额': row.get('总成交额', 0.0),
                        '净流入': row.get('净流入', 0.0),
                        '上涨家数': row.get('上涨家数', 0),
                        '下跌家数': row.get('下跌家数', 0),
                        '换手率': 0.0,  # 暂时没有换手率数据，设为0.0
                        '领涨股': row.get('领涨股', ''),
                        '领涨股-最新价': row.get('领涨股-最新价', 0.0),
                        '领涨股-涨跌幅': row.get('领涨股-涨跌幅', 0.0),
                        'request_date': current_date,  # 当前请求日期
                        'sector_code': '',  # 暂时没有代码信息，因为summary接口不提供
                        'sector_name': row.get('板块', ''),
                        'cons_num': row.get('上涨家数', 0) + row.get('下跌家数', 0),  # 成份股数 = 上涨+下跌
                        'change_percent': row.get('涨跌幅', 0.0),
                        'up_count': row.get('上涨家数', 0),  # 上涨家数
                        'down_count': row.get('下跌家数', 0),  # 下跌家数
                        'leader_stock': row.get('领涨股', ''),  # 领涨股票
                        'leader_change': row.get('领涨股-涨跌幅', 0.0),  # 领涨股票涨跌幅
                        'total_mv': '',  # 暂时没有总市值数据
                        'float_mv': '',  # 暂时没有流通市值数据
                        'day': row.get('日期', '')

                    }
                    result.append(sector_info)
                
                self.logger.info(f"成功获取同花顺{len(result)} 个行业板块信息")
                # 获取数据后自动存储到数据库
                self.save_industry_sector_data_to_db(result)
                return result
            else:
                self.logger.warning("未能获取到行业板块数据，尝试其他方法")
                
        except Exception as e:
            self.logger.warning(f"同花顺行业板块汇总接口失败: {e}")
            
            # 尝试使用东财的行业板块名称接口作为备选
            try:
                from datetime import datetime  # 在异常处理内部导入datetime
                self.logger.info("尝试使用东财行业板块接口")
                industry_df = ak.stock_board_industry_name_em()
                
                if not industry_df.empty:
                    result = []
                    for _, row in industry_df.iterrows():
                        sector_info = {
                            '序号': 0,  # 东财接口没有序号
                            '板块': row.get('板块名称', ''),
                            '涨跌幅': row.get('涨跌幅', 0.0),
                            '总成交量': 0.0,  # 东财接口没有总成交量
                            '总成交额': 0.0,  # 东财接口没有总成交额
                            '净流入': 0.0,  # 东财接口没有净流入
                            '上涨家数': 0,  # 东财接口没有上涨家数
                            '下跌家数': 0,  # 东财接口没有下跌家数
                            '换手率': row.get('换手率', 0.0),  # 东财接口提供换手率
                            '领涨股': '',  # 东财接口没有领涨股
                            '领涨股-最新价': 0.0,  # 东财接口没有领涨股-最新价
                            '领涨股-涨跌幅': 0.0,  # 东财接口没有领涨股-涨跌幅
                            'request_date': datetime.now().strftime('%Y-%m-%d'),  # 当前请求日期
                            'sector_code': row.get('板块代码', ''),
                            'sector_name': row.get('板块名称', ''),
                            'cons_num': row.get('成份个数', 0),  # 成份股数量
                            'price': row.get('最新价', 0.0),
                            'change_percent': row.get('涨跌幅', 0.0),
                            'turnover_rate': row.get('换手率', 0.0),  # 换手率
                            'up_count': 0,  # 东财接口没有上涨家数
                            'down_count': 0,  # 东财接口没有下跌家数
                            'leader_stock': row.get('领涨股票', ''),  # 领涨股票
                            'leader_change': row.get('领涨股票涨跌幅', 0.0),  # 领涨股票涨跌幅
                            'total_mv': row.get('总市值', ''),  # 总市值
                            'float_mv': row.get('流通市值', ''),  # 流通市值
                            'day': row.get('日期', '')
                        }
                        result.append(sector_info)
                    
                    self.logger.info(f"通过东财接口成功获取 {len(result)} 个行业板块信息")
                    # 获取数据后自动存储到数据库
                    self.save_industry_sector_data_to_db(result)
                    return result
            except Exception as em_e:
                self.logger.warning(f"东财行业板块接口也失败: {em_e}")
            
        
        # 如果所有方法都失败，返回空列表
        self.logger.warning("所有获取行业板块数据的方法都失败，返回空列表")
        return []

    # def fetch_sector_data(self, date: datetime) -> List[Dict[str, Any]]:
    #     """获取板块数据"""
    #     try:
    #         if not self.is_initialized:
    #             self.initialize()
                
    #         # 获取概念板块数据
    #         try:
    #             date_str = date.strftime("%Y%m%d") if isinstance(date, datetime) else str(date)
                
    #             # 先获取板块列表，再获取历史数据
    #             concept_names_df = ak.stock_board_concept_name_em()
                
    #             sector_data = []
    #             if not concept_names_df.empty:
    #                 # 取前几个板块进行测试
    #                 for _, concept_row in concept_names_df.head(5).iterrows():
    #                     concept_code = concept_row.get('板块代码', '')
    #                     concept_name = concept_row.get('板块名称', '')
                        
    #                     try:
    #                         # 获取具体板块的历史数据
    #                         concept_hist_df = ak.stock_board_concept_hist_em(
    #                             period="daily",
    #                             start_date=date_str,
    #                             end_date=date_str,
    #                             symbol=concept_code
    #                         )
                            
    #                         if not concept_hist_df.empty:
    #                             for _, row in concept_hist_df.iterrows():
    #                                 # 确保日期是字符串格式
    #                                 date_str_from_row = str(row['日期'])
    #                                 sector_info = {
    #                                     'sector_code': str(concept_code),
    #                                     'sector_name': str(concept_name),
    #                                     'date': datetime.strptime(date_str_from_row, "%Y-%m-%d"),
    #                                     'close': float(row['收盘']) if pd.notna(row['收盘']) else 0.0,
    #                                     'change_percent': float(row['涨跌幅']) if pd.notna(row['涨跌幅']) else 0.0,
    #                                     'volume': int(float(row['成交量'])) if pd.notna(row['成交量']) else 0,
    #                                     'turnover': float(row['成交额']) if pd.notna(row['成交额']) else 0.0,
    #                                 }
    #                                 sector_data.append(sector_info)
    #                     except Exception as e:
    #                         self.logger.debug(f"获取板块 {concept_code} 数据失败: {str(e)}")
    #                         continue
    #             else:
    #                 # 如果板块列表为空，尝试获取行业板块
    #                 try:
    #                     sector_df = ak.stock_board_industry_hist_em(
    #                         period="daily",
    #                         start_date=date_str,
    #                         end_date=date_str,
    #                         adjust=""
    #                     )
    #                     if not sector_df.empty:
    #                         for _, row in sector_df.iterrows():
    #                             date_str_from_row = str(row['日期'])
    #                             sector_info = {
    #                                 'sector_code': str(row.get('板块代码', '')),
    #                                 'sector_name': str(row.get('板块名称', '')),
    #                                 'date': datetime.strptime(date_str_from_row, "%Y-%m-%d"),
    #                                 'close': float(row['收盘']) if pd.notna(row['收盘']) else 0.0,
    #                                 'change_percent': float(row['涨跌幅']) if pd.notna(row['涨跌幅']) else 0.0,
    #                                 'volume': int(float(row['成交量'])) if pd.notna(row['成交量']) else 0,
    #                                 'turnover': float(row['成交额']) if pd.notna(row['成交额']) else 0.0,
    #                             }
    #                             sector_data.append(sector_info)
    #                 except Exception as e:
    #                     self.logger.warning(f"备选板块数据获取也失败: {str(e)}")
    #                     sector_data = []
    #         except Exception as e:
    #             self.logger.warning(f"获取板块数据失败，可能是指定日期无数据: {str(e)}")
    #             sector_data = []
                    
    #         return sector_data
    #     except Exception as e:
    #         raise DataCollectionError(f"获取板块数据失败: {str(e)}")

    def get_all_concept_sectors(self) -> List[Dict]:
        """
        获取所有概念板块
        
        Returns:
            List[Dict]: 概念板块列表，每个元素包含板块代码、名称等信息
        """
        try:
            # 尝试使用东财的概念板块名称接口作为主接口
            from datetime import datetime  # 确保datetime可用
            try:
                self.logger.info("尝试使用东财概念板块接口")
                concept_df = ak.stock_board_concept_name_em()
                
                if not concept_df.empty:
                    result = []
                    for _, row in concept_df.iterrows():
                        sector_info = {
                            '排名': row.get('排名', 0),  # 与接口返回保持一致
                            '板块名称': row.get('板块名称', ''),  # 与接口返回保持一致
                            '板块代码': row.get('板块代码', ''),  # 与接口返回保持一致
                            '最新价': row.get('最新价', 0.0),  # 与接口返回保持一致
                            '涨跌额': row.get('涨跌额', 0.0),  # 与接口返回保持一致
                            '涨跌幅': row.get('涨跌幅', 0.0),  # 与接口返回保持一致
                            '总市值': row.get('总市值', ''),  # 与接口返回保持一致
                            '换手率': row.get('换手率', 0.0),  # 与接口返回保持一致
                            '上涨家数': row.get('上涨家数', 0),  # 与接口返回保持一致
                            '下跌家数': row.get('下跌家数', 0),  # 与接口返回保持一致
                            '领涨股票': row.get('领涨股票', ''),  # 与接口返回保持一致
                            '领涨股票-涨跌幅': row.get('领涨股票-涨跌幅', 0.0),  # 与接口返回保持一致
                            'request_date': datetime.now().strftime('%Y-%m-%d'),  # 当前请求日期
                            'sector_code': row.get('板块代码', ''),
                            'sector_name': row.get('板块名称', ''),
                            'cons_num': row.get('上涨家数', 0) + row.get('下跌家数', 0),  # 成份股数量
                            'change_percent': row.get('涨跌幅', 0.0),
                            'turnover_rate': row.get('换手率', 0.0),  # 换手率
                            'up_count': row.get('上涨家数', 0),  # 上涨家数
                            'down_count': row.get('下跌家数', 0),  # 下跌家数
                            'leader_stock': row.get('领涨股票', ''),  # 领涨股票
                            'leader_change': row.get('领涨股票-涨跌幅', 0.0),  # 领涨股票涨跌幅
                            'total_mv': row.get('总市值', ''),  # 总市值
                            'day': '',
                            'drive_event': ''  # 东财接口没有驱动事件字段
                        }
                        result.append(sector_info)
                    
                    self.logger.info(f"通过东财接口成功获取 {len(result)} 个概念板块信息")
                    # 获取数据后自动存储到数据库
                    self.save_concept_sector_data_to_db(result)
                    return result
            except Exception as em_e:
                self.logger.warning(f"东财概念板块接口失败: {em_e}")
            
            # 如果东财接口失败，尝试使用同花顺概念板块汇总接口作为备选
            try:
                concept_df = ak.stock_board_concept_summary_ths()
                
                if not concept_df.empty:
                    result = []
                    current_date = datetime.now().strftime('%Y-%m-%d')  # 预先生成日期字符串
                    for _, row in concept_df.iterrows():
                        
                        sector_info = {
                            '日期': str(row.get('日期', '')),  # 与接口返回保持一致
                            '概念名称': row.get('概念名称', ''),
                            '驱动事件': row.get('驱动事件', ''),
                            '龙头股': row.get('龙头股', ''),
                            '成分股数量': row.get('成分股数量', 0),  # 与接口返回保持一致
                            'request_date': current_date,  # 当前请求日期
                            'sector_code': '',  # 同花顺汇总接口没有板块代码
                            'sector_name': row.get('概念名称', ''),
                            'cons_num': row.get('成分股数量', 0),
                            'change_percent': 0.0,  # 同花顺汇总接口没有涨跌幅
                            'up_count': 0,  # 同花顺汇总接口没有上涨家数
                            'down_count': 0,  # 同花顺汇总接口没有下跌家数
                            'turnover_rate': 0.0,  # 同花顺汇总接口没有换手率
                            'leader_stock': row.get('龙头股', ''),
                            'leader_change': 0.0,  # 同花顺汇总接口没有龙头股涨跌幅
                            'total_mv': '',  # 同花顺汇总接口没有总市值
                            'day': str(row.get('日期', '')),
                            'drive_event': row.get('驱动事件', '')
                        }
                        result.append(sector_info)
                    
                    self.logger.info(f"通过同花顺接口成功获取 {len(result)} 个概念板块信息")
                    # 获取数据后自动存储到数据库
                    self.save_concept_sector_data_to_db(result)
                    return result
                else:
                    self.logger.warning("未能获取到概念板块数据，尝试其他方法")
                    
            except Exception as ths_e:
                self.logger.warning(f"同花顺概念板块汇总接口失败: {ths_e}")
            
        except Exception as e:
            self.logger.error(f"获取概念板块数据时发生异常: {str(e)}")
        
        # 如果所有方法都失败，返回空列表
        self.logger.warning("所有获取概念板块数据的方法都失败，返回空列表")
        return []

    def save_industry_sector_data_to_db(self, sector_data_list: List[Dict[str, Any]]) -> bool:
        """
        将行业板块数据存储到数据库
        
        Args:
            sector_data_list: 行业板块数据列表
            
        Returns:
            bool: 保存是否成功
        """
        try:
            with self.db_manager.get_session() as session:
                service = StockLimitDataService(session)
                
                # 调用服务类的保存方法
                success = service.save_sector_data_batch(sector_data_list, 'INDUSTRY')
                
                if success:
                    self.logger.info(f"成功将 {len(sector_data_list)} 条行业板块数据存储到数据库")
                else:
                    self.logger.error("存储行业板块数据到数据库失败")
                
                return success
                
        except Exception as e:
            self.logger.error(f"存储行业板块数据到数据库时发生异常: {str(e)}")
            return False

    def save_concept_sector_data_to_db(self, sector_data_list: List[Dict[str, Any]]) -> bool:
        """
        将概念板块数据存储到数据库
        
        Args:
            sector_data_list: 概念板块数据列表
            
        Returns:
            bool: 保存是否成功
        """
        try:
            with self.db_manager.get_session() as session:
                service = StockLimitDataService(session)
                
                # 调用服务类的保存方法
                success = service.save_sector_data_batch(sector_data_list, 'CONCEPT')
                
                if success:
                    self.logger.info(f"成功将 {len(sector_data_list)} 条概念板块数据存储到数据库")
                else:
                    self.logger.error("存储概念板块数据到数据库失败")
                
                return success
                
        except Exception as e:
            self.logger.error(f"存储概念板块数据到数据库时发生异常: {str(e)}")
            return False

    #获取股票所属板块和概念    
    def get_stock_sectors_and_concepts(self, stock_code: str) -> Dict:
        """
        获取股票所属板块和概念
        
        Args:
            stock_code: 股票代码
            
        Returns:
            {
                'industry': '行业名称',
                'sector': '板块名称',
                'concepts': ['概念1', '概念2', ...],
                'region': '地域'
            }
        """
        # 检查缓存
        if hasattr(self, 'cache') and stock_code in self.cache:
            return self.cache[stock_code]
        
        try:
            result = {
                'industry': '',
                'sector': '',
                'concepts': [],
                'region': ''
            }
            
            # 方法1: 使用个股资料接口（CNINFO公司资料）
            try:
                stock_profile = ak.stock_profile_cninfo(symbol=stock_code)
                if not stock_profile.empty:
                    # 根据实际返回的列名来获取数据
                    if '所属行业' in stock_profile.columns:
                        result['industry'] = stock_profile['所属行业'].iloc[0] if pd.notna(stock_profile['所属行业'].iloc[0]) else ''
                    if '所属市场' in stock_profile.columns:
                        result['sector'] = stock_profile['所属市场'].iloc[0] if pd.notna(stock_profile['所属市场'].iloc[0]) else ''
            except Exception as e:
                self.logger.warning(f"获取股票 {stock_code} CNINFO资料失败: {e}")
            
            # 方法2: 尝试使用个股信息接口（EM）
            if not result['industry']:  # 如果上面没获取到行业信息，尝试另一个接口
                try:
                    stock_info_em = ak.stock_individual_info_em(symbol=stock_code)
                    if not stock_info_em.empty:
                        industry_info = stock_info_em[stock_info_em['item'] == '行业']
                        if not industry_info.empty:
                            result['industry'] = industry_info['value'].iloc[0] if pd.notna(industry_info['value'].iloc[0]) else ''
                        
                        # 查找板块相关信息
                        sector_info = stock_info_em[stock_info_em['item'] == '概念']
                        if not sector_info.empty:
                            sector_value = sector_info['value'].iloc[0] if pd.notna(sector_info['value'].iloc[0]) else ''
                            if sector_value:
                                result['sector'] = sector_value
                except Exception as e:
                    self.logger.warning(f"获取股票 {stock_code} EM资料失败: {e}")
            
            # 方法3: 获取股票所属概念板块
            try:
                concept_df = ak.stock_board_concept_cons_em(symbol=stock_code)
                if not concept_df.empty:
                    concepts = concept_df['板块名称'].unique().tolist()
                    # 过滤掉空值
                    concepts = [c for c in concepts if pd.notna(c) and c.strip()]
                    result['concepts'] = concepts
            except Exception as e:
                self.logger.debug(f"获取股票 {stock_code} 概念板块失败: {e}")
            
            # 方法4: 获取地域信息
            try:
                # 通过市场判断地域
                if stock_code.startswith('6'):
                    result['region'] = '上海'
                elif stock_code.startswith('0') or stock_code.startswith('3'):
                    result['region'] = '深圳'
                elif stock_code.startswith('8'):
                    result['region'] = '北京'
                else:
                    result['region'] = '未知'
            except:
                result['region'] = '未知'
            
            # 初始化缓存并存储结果
            if not hasattr(self, 'cache'):
                self.cache = {}
            self.cache[stock_code] = result
            
            return result
            
        except Exception as e:
            self.logger.error(f"获取股票 {stock_code} 板块信息失败: {e}")
            return {
                'industry': '',
                'sector': '',
                'concepts': [],
                'region': ''
            }
    
    def fetch_fund_flow(self, symbol: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取资金流向数据"""
        try:
            if not self.is_initialized:
                self.initialize()
                
            # 获取个股资金流向数据，适配不同版本的AKShare
            fund_flow_data = []
            
            # 根据股票代码判断市场
            if symbol.startswith('60'):
                market = 'sh'
            elif symbol.startswith('00') or symbol.startswith('30'):
                market = 'sz'
            elif symbol.startswith('8'):
                market = 'bj'
            else:
                market = 'sh'  # 默认为上海市场
            
            try:
                # 尝试获取资金流向数据，使用多种可能的函数
                try:
                    # 尝试使用较新版本的函数
                    fund_flow_df = ak.stock_individual_fund_flow_em(symbol=symbol, market=market)
                except (TypeError, AttributeError):
                    # 如果上面的方法不行，尝试其他函数
                    try:
                        # 某些版本可能不需要market参数
                        fund_flow_df = ak.stock_individual_fund_flow_em(symbol=symbol)
                    except (TypeError, AttributeError):
                        # 尝试旧版本的函数
                        fund_flow_df = ak.stock_individual_fund_flow(symbol=symbol)
                        
                if not fund_flow_df.empty:
                    for _, row in fund_flow_df.iterrows():
                        print(row)
                        # 确保日期是字符串格式
                        date_str = str(row.get('日期', datetime.now().strftime('%Y-%m-%d')))
                        fund_flow_record = {
                            'symbol': symbol,
                            'date': datetime.strptime(date_str, "%Y-%m-%d"),
                            'main_net_inflow': float(row.get('主力净流入', 0)) if pd.notna(row.get('主力净流入', 0)) else 0.0,
                            'small_net_inflow': float(row.get('小单净流入', 0)) if pd.notna(row.get('小单净流入', 0)) else 0.0,
                            'big_net_inflow': float(row.get('大单净流入', 0)) if pd.notna(row.get('大单净流入', 0)) else 0.0,
                            'super_net_inflow': float(row.get('超大单净流入', 0)) if pd.notna(row.get('超大单净流入', 0)) else 0.0,
                            'total_funds_inflow': float(row.get('净流入', 0)) if pd.notna(row.get('净流入', 0)) else 0.0,
                        }
                        fund_flow_data.append(fund_flow_record)
            except Exception as e:
                self.logger.debug(f"获取资金流向数据时出错 {str(e)}，尝试备选方案")
                # 如果上述方法都失败，返回空列表
                fund_flow_data = []
                
                # 可以尝试其他备选方法，如获取汇总数据等
                try:
                    # 尝试获取汇总的资金流向数据
                    pass  # 这里可以添加其他备选方法
                except:
                    pass
                
            return fund_flow_data
        except Exception as e:
            raise DataCollectionError(f"获取资金流向数据失败: {str(e)}")
    
    def collect(self, *args, **kwargs) -> Any:
        """执行数据采集"""
        # 根据参数决定采集哪种数据
        data_type = kwargs.get('data_type', 'stock_list')
        
        if data_type == 'stock_list':
            return self.fetch_stock_list()
        elif data_type == 'daily_data':
            symbol = kwargs.get('symbol')
            start_date = kwargs.get('start_date')
            end_date = kwargs.get('end_date')
            if not all([symbol, start_date, end_date]):
                raise ValueError("采集日线数据需要提供symbol, start_date, end_date参数")
            return self.fetch_daily_data(symbol, start_date, end_date)
        elif data_type == 'limit_data':
            symbol = kwargs.get('symbol')
            start_date = kwargs.get('start_date')
            end_date = kwargs.get('end_date')
            if not all([symbol, start_date, end_date]):
                raise ValueError("采集涨跌停数据需要提供symbol, start_date, end_date参数")
            return self.fetch_limit_data(symbol, start_date, end_date)
        # elif data_type == 'sector_data':
        #     date = kwargs.get('date', datetime.now())
        #     return self.fetch_sector_data(date)
        elif data_type == 'fund_flow':
            symbol = kwargs.get('symbol')
            start_date = kwargs.get('start_date')
            end_date = kwargs.get('end_date')
            if not all([symbol, start_date, end_date]):
                raise ValueError("采集资金流向数据需要提供symbol, start_date, end_date参数")
            return self.fetch_fund_flow(symbol, start_date, end_date)
        else:
            raise ValueError(f"不支持的数据类型: {data_type}")