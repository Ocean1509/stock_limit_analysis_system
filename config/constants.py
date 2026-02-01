"""
常量定义
"""
from enum import Enum


# 股票市场类型
class MarketType(Enum):
    SH = "SH"  # 上海证券交易所
    SZ = "SZ"  # 深圳证券交易所
    BJ = "BJ"  # 北京证券交易所


# 股票涨跌幅限制
class LimitType(Enum):
    NORMAL = 0.10  # 普通股票 10%
    STAR = 0.20   # 科创板、创业板 20%
    ST = 0.05      # ST股票 5%


# 数据频率类型
class FrequencyType(Enum):
    DAILY = "daily"      # 日线
    WEEKLY = "weekly"    # 周线
    MONTHLY = "monthly"  # 月线
    MINUTE = "minute"    # 分钟线


# 板块分类
class SectorType(Enum):
    TMT = "TMT"              # 科技、媒体、通信
    FINANCE = "FINANCE"      # 金融
    CONSUMER = "CONSUMER"    # 消费
    HEALTHCARE = "HEALTHCARE"  # 医疗健康
    INDUSTRY = "INDUSTRY"    # 工业制造
    ENERGY = "ENERGY"        # 能源
    REAL_ESTATE = "REAL_ESTATE"  # 房地产
    UTILITIES = "UTILITIES"   # 公用事业
    MATERIALS = "MATERIALS"   # 原材料
    OTHER = "OTHER"          # 其他


# 交易状态
class TradeStatus(Enum):
    TRADING = "trading"      # 正常交易
    SUSPENDED = "suspended"  # 停牌
    DELISTED = "delisted"    # 退市


# 任务类型
class TaskType(Enum):
    DATA_COLLECTION = "data_collection"    # 数据采集
    DATA_PROCESSING = "data_processing"    # 数据处理
    ANALYSIS = "analysis"                  # 分析计算
    REPORT_GENERATION = "report_generation"  # 报告生成
    ALERT_MONITORING = "alert_monitoring"    # 预警监控


# 消息通知类型
class NotificationType(Enum):
    EMAIL = "email"
    WECHAT = "wechat"
    SMS = "sms"
    TELEGRAM = "telegram"


# 风险等级
class RiskLevel(Enum):
    LOW = "low"      # 低风险
    MEDIUM = "medium"  # 中风险
    HIGH = "high"    # 高风险
    EXTREME = "extreme"  # 极高风险


# 评分等级
class ScoreLevel(Enum):
    EXCELLENT = "excellent"  # 优秀 90-100分
    GOOD = "good"            # 良好 75-89分
    AVERAGE = "average"      # 一般 60-74分
    POOR = "poor"            # 较差 0-59分


# 默认常量值
DEFAULT_LIMIT_UP_THRESHOLD = 0.095  # 涨停阈值(考虑误差)
DEFAULT_LIMIT_DOWN_THRESHOLD = -0.095  # 跌停阈值(考虑误差)
MAX_STOCK_CODE_LENGTH = 6  # 股票代码最大长度
MIN_DATA_RETENTION_DAYS = 30  # 最小数据保留天数