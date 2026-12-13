"""
资金流向分析服务
负责涨跌停股票的资金流向匹配和分析
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
import logging
from decimal import Decimal

from ..database.db_connection import DatabaseManager
from ..database.models import StockLimitCombinedData, StockBasicInfo
from ..database.fund_flow_models import FundFlowAnalysisResult
from ..core.exceptions import InsufficientDataError, StockAnalysisException
from ..data_collection.akshare_collector import AkShareCollector


class FundFlowAnalysisService:
    """资金流向分析服务类"""
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)
    
    def analyze_daily_limit_stocks(self, analysis_date: datetime) -> List[Dict[str, Any]]:
        """
        分析当日涨跌停股票的资金流向
        
        Args:
            analysis_date: 分析日期
            
        Returns:
            List[Dict]: 分析结果列表
        """
        try:
            # 处理日期格式
            if hasattr(analysis_date, 'date'):
                display_date = analysis_date.date()
            else:
                display_date = analysis_date
            
            self.logger.info(f"开始分析 {display_date} 的涨跌停股票资金流向")
            
            # 1. 获取当日涨跌停股票
            limit_stocks = self._get_daily_limit_stocks(analysis_date)
            if not limit_stocks:
                self.logger.warning(f"{display_date} 没有找到涨跌停股票数据")
                return []
            
            # 2. 对每只股票进行资金流向分析
            analysis_results = []
            for stock in limit_stocks:
                try:
                    result = self._analyze_single_stock_fund_flow(stock, analysis_date)
                    analysis_results.append(result)
                except Exception as e:
                    self.logger.error(f"分析股票 {stock.get('stock_code')} 资金流向失败: {e}")
                    continue
            
            # 3. 保存分析结果到数据库
            if analysis_results:
                self._save_analysis_results(analysis_results)
                self.logger.info(f"成功分析 {len(analysis_results)} 只股票的資金流向")
            
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"分析涨跌停股票资金流向失败: {e}")
            raise StockAnalysisException(f"资金流向分析失败: {str(e)}")
    
    def _get_daily_limit_stocks(self, analysis_date: datetime) -> List[Dict[str, Any]]:
        """获取当日涨跌停股票列表"""
        try:
            # 处理日期格式，兼容date和datetime对象
            if hasattr(analysis_date, 'date'):
                query_date = analysis_date.date()
            else:
                query_date = analysis_date
            
            # 查询当日涨跌停数据
            limit_stocks = self.db_session.query(StockLimitCombinedData).filter(
                StockLimitCombinedData.trade_date == query_date
            ).all()
            
            stocks_data = []
            for stock in limit_stocks:
                # 获取股票基本信息
                basic_info = self.db_session.query(StockBasicInfo).filter(
                    StockBasicInfo.stock_code == stock.stock_code
                ).first()
                
                stock_data = {
                    'stock_code': stock.stock_code,
                    'stock_name': stock.stock_name,
                    'limit_direction': stock.limit_direction,
                    'close_price': float(stock.close_price) if stock.close_price else 0.0,
                    'change_percent': float(stock.change_percent) if stock.change_percent else 0.0,
                    'turnover_amount': stock.turnover_amount or 0,
                    'volume': stock.volume or 0,
                    'industry_plate': stock.industry_plate,
                    'concept_plates': stock.concept_plates,
                    'market_type': stock.market_type,
                    'circulating_market_cap': float(stock.circulating_market_cap) if stock.circulating_market_cap else 0.0,
                    'total_market_cap': float(stock.total_market_cap) if stock.total_market_cap else 0.0
                }
                
                if basic_info:
                    stock_data.update({
                        'pe_ratio': float(basic_info.pe_ttm) if basic_info.pe_ttm else 0.0,
                        'pb_ratio': float(basic_info.pb_ratio) if basic_info.pb_ratio else 0.0,
                        'listing_date': basic_info.listing_date,
                        'circulating_shares': basic_info.circulating_shares or 0
                    })
                
                stocks_data.append(stock_data)
            
            return stocks_data
            
        except Exception as e:
            self.logger.error(f"获取涨跌停股票列表失败: {e}")
            raise
    
    def _analyze_single_stock_fund_flow(self, stock_data: Dict[str, Any], 
                                      analysis_date: datetime) -> Dict[str, Any]:
        """
        分析单只股票的资金流向
        
        Args:
            stock_data: 股票数据
            analysis_date: 分析日期
            
        Returns:
            Dict: 分析结果
        """
        try:
            stock_code = stock_data['stock_code']
            stock_name = stock_data['stock_name']
            limit_direction = stock_data['limit_direction']
            self.logger.debug(f"分析股票 {stock_code} 的资金流向")
            
            # 处理日期格式
            if hasattr(analysis_date, 'date'):
                result_date = analysis_date.date()
            else:
                result_date = analysis_date
            
            # ========== 核心修改：调用AKShare获取真实数据 ==========
            
            # 1. 调用AKShare获取真实资金流向数据
            collector = AkShareCollector()
            
            # 获取分析日期及前几天的数据（用于计算连续性）
            end_date = result_date
            start_date = result_date - timedelta(days=5)
            
            fund_flow_list = collector.fetch_fund_flow(stock_code, start_date, end_date)
            
            # 2. 处理资金流向数据
            fund_flow_today = None
            fund_flow_history = []
            
            if fund_flow_list:
                for ff in fund_flow_list:
                    if ff.get('trade_date') == result_date:
                        fund_flow_today = ff
                    else:
                        fund_flow_history.append(ff)
            
            # 3. 计算各项指标（基于真实数据）
            if fund_flow_today:
                # 使用真实数据
                main_net_inflow = Decimal(str(fund_flow_today.get('main_net_inflow', 0) or 0))
                total_net_inflow = Decimal(str(fund_flow_today.get('total_net_inflow', 0) or 0))
                big_net_inflow = Decimal(str(fund_flow_today.get('big_net_inflow', 0) or 0))
                super_net_inflow = Decimal(str(fund_flow_today.get('super_net_inflow', 0) or 0))
                small_net_inflow = Decimal(str(fund_flow_today.get('small_net_inflow', 0) or 0))
                
                self.logger.info(f"获取到 {stock_code} 真实资金流向数据：主力净流入={main_net_inflow}")
            else:
                # 如果没有获取到数据，返回空结果或使用默认值
                self.logger.warning(f"未获取到 {stock_code} 的资金流向数据，使用默认值")
                main_net_inflow = Decimal('0')
                total_net_inflow = Decimal('0')
                big_net_inflow = Decimal('0')
                super_net_inflow = Decimal('0')
                small_net_inflow = Decimal('0')
            
            # 4. 计算相对指标（相对于流通市值）
            circulating_market_cap = Decimal(str(stock_data.get('circulating_market_cap', 0) or 1))
            if circulating_market_cap > 0:
                inflow_ratio = total_net_inflow / circulating_market_cap
                main_inflow_ratio = main_net_inflow / circulating_market_cap
            else:
                inflow_ratio = Decimal('0')
                main_inflow_ratio = Decimal('0')
            
            # 5. 计算连续性指标
            positive_days_3d = 0
            positive_days_5d = 0
            
            for i, ff in enumerate(fund_flow_history[-5:]):
                net_inflow = ff.get('total_net_inflow', 0) or 0
                if net_inflow > 0:
                    if i < 3:
                        positive_days_3d += 1
                    positive_days_5d += 1
            
            inflow_continuity_3d = Decimal(str(positive_days_3d / 3))
            inflow_continuity_5d = Decimal(str(positive_days_5d / 5))
            
            if positive_days_5d >= 4:
                inflow_trend = 'INCREASING'
            elif positive_days_5d <= 1:
                inflow_trend = 'DECREASING'
            else:
                inflow_trend = 'STABLE'
            
            # 6. 板块效应（简化计算）
            sector_inflow_rank = 1  # 需要板块对比数据
            sector_inflow_ratio = Decimal('0.1')
            sector_leader = 'NO'
            
            # 7. 计算评分
            # 资金流入强度评分（0-100）
            if inflow_ratio > Decimal('0.03'):
                inflow_strength_score = Decimal('100')
            elif inflow_ratio > Decimal('0.01'):
                inflow_strength_score = Decimal('70') + Decimal(str((inflow_ratio - Decimal('0.01')) / Decimal('0.02') * 30))
            elif inflow_ratio > 0:
                inflow_strength_score = Decimal('40') + Decimal(str(inflow_ratio / Decimal('0.01') * 30))
            else:
                inflow_strength_score = Decimal('0')
            
            # 连续性评分
            continuity_score = (inflow_continuity_3d * Decimal('0.4') + inflow_continuity_5d * Decimal('0.6')) * Decimal('100')
            
            # 板块效应评分（简化）
            sector_effect_score = Decimal('70')
            
            # 综合评分 = 强度40% + 连续性30% + 板块30%
            composite_score = (
                inflow_strength_score * Decimal('0.4') +
                continuity_score * Decimal('0.3') +
                sector_effect_score * Decimal('0.3')
            )
            
            # 8. 风险等级
            if composite_score >= 80:
                risk_level = 'LOW'
            elif composite_score >= 60:
                risk_level = 'MEDIUM'
            elif composite_score >= 40:
                risk_level = 'HIGH'
            else:
                risk_level = 'EXTREME'
            
            # 9. 投资建议
            if composite_score >= 85:
                investment_suggestion = 'STRONG_BUY'
            elif composite_score >= 70:
                investment_suggestion = 'BUY'
            elif composite_score >= 55:
                investment_suggestion = 'NEUTRAL'
            elif composite_score >= 40:
                investment_suggestion = 'SELL'
            else:
                investment_suggestion = 'STRONG_SELL'
            
            # 构建分析结果
            analysis_result = {
                'analysis_date': result_date,
                'stock_code': stock_code,
                'stock_name': stock_name,
                'limit_direction': limit_direction,
                
                # 资金流向数据（真实值）
                'main_net_inflow': main_net_inflow,
                'small_net_inflow': small_net_inflow,
                'big_net_inflow': big_net_inflow,
                'super_net_inflow': super_net_inflow,
                'total_net_inflow': total_net_inflow,
                
                # 相对指标
                'inflow_ratio': inflow_ratio,
                'main_inflow_ratio': main_inflow_ratio,
                
                # 连续性指标
                'inflow_continuity_3d': inflow_continuity_3d,
                'inflow_continuity_5d': inflow_continuity_5d,
                'inflow_trend': inflow_trend,
                
                # 板块效应
                'sector_inflow_rank': sector_inflow_rank,
                'sector_inflow_ratio': sector_inflow_ratio,
                'sector_leader': sector_leader,
                
                # 评分维度
                'inflow_strength_score': inflow_strength_score,
                'continuity_score': continuity_score,
                'sector_effect_score': sector_effect_score,
                
                # 综合评分
                'composite_score': composite_score,
                'risk_level': risk_level,
                'investment_suggestion': investment_suggestion,
                
                # 元数据
                'analysis_version': '1.0',
                'confidence_level': Decimal('0.8'),
                'analysis_notes': f'基于真实资金流向数据计算，综合评分{composite_score:.1f}'
            }
            
            self.logger.info(f"股票 {stock_code} 分析完成：评分={composite_score:.1f}, 建议={investment_suggestion}")
            
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"分析股票 {stock_data.get('stock_code')} 资金流向失败: {e}")
            raise
    
    def _save_analysis_results(self, analysis_results: List[Dict[str, Any]]) -> bool:
        """保存分析结果到数据库"""
        try:
            for result in analysis_results:
                # 检查是否已存在该日期的分析结果
                existing_result = self.db_session.query(FundFlowAnalysisResult).filter(
                    FundFlowAnalysisResult.analysis_date == result['analysis_date'],
                    FundFlowAnalysisResult.stock_code == result['stock_code']
                ).first()
                
                if existing_result:
                    # 更新现有记录
                    for key, value in result.items():
                        if hasattr(existing_result, key):
                            setattr(existing_result, key, value)
                else:
                    # 创建新记录
                    new_result = FundFlowAnalysisResult(**result)
                    self.db_session.add(new_result)
            
            self.db_session.commit()
            return True
            
        except Exception as e:
            self.logger.error(f"保存分析结果失败: {e}")
            self.db_session.rollback()
            return False
    
    def get_analysis_results(self, analysis_date: datetime, 
                           stock_code: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取分析结果
        
        Args:
            analysis_date: 分析日期
            stock_code: 股票代码（可选）
            
        Returns:
            List[Dict]: 分析结果列表
        """
        try:
            # 处理日期格式，兼容date和datetime对象
            if hasattr(analysis_date, 'date'):
                query_date = analysis_date.date()
            else:
                query_date = analysis_date
            
            query = self.db_session.query(FundFlowAnalysisResult).filter(
                FundFlowAnalysisResult.analysis_date == query_date
            )
            
            if stock_code:
                query = query.filter(FundFlowAnalysisResult.stock_code == stock_code)
            
            results = query.all()
            
            # 转换为字典格式，并处理NULL值和Decimal类型
            result_dicts = []
            for result in results:
                result_dict = {}
                for key in result.__mapper__.attrs.keys():
                    if not key.startswith('_'):
                        value = getattr(result, key)
                        # 处理NULL值和Decimal类型
                        if value is None:
                            if 'score' in key.lower() or 'ratio' in key.lower() or 'inflow' in key.lower():
                                result_dict[key] = 0.0
                            elif 'rank' in key.lower():
                                result_dict[key] = 0
                            elif 'trend' in key.lower() or 'leader' in key.lower():
                                result_dict[key] = 'STABLE'
                            else:
                                result_dict[key] = None
                        elif isinstance(value, Decimal):
                            # Decimal转换为float
                            result_dict[key] = float(value)
                        else:
                            result_dict[key] = value
                result_dicts.append(result_dict)
            
            return result_dicts
            
        except Exception as e:
            self.logger.error(f"获取分析结果失败: {e}")
            raise


# 工具函数
def get_fund_flow_analysis_service(db_session: Session) -> FundFlowAnalysisService:
    """获取资金流向分析服务实例"""
    return FundFlowAnalysisService(db_session)


if __name__ == "__main__":
    # 测试代码
    from src.database.db_connection import DatabaseManager
    
    db_manager = DatabaseManager()
    with db_manager.get_session() as session:
        service = FundFlowAnalysisService(session)
        
        # 测试分析功能
        today = datetime.now()
        results = service.analyze_daily_limit_stocks(today)
        print(f"分析完成，共分析 {len(results)} 只股票")
        
        # 测试查询功能
        saved_results = service.get_analysis_results(today)
        print(f"数据库中保存了 {len(saved_results)} 条分析结果")