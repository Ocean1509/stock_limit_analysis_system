"""
基类定义
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging


class BaseAnalyzer(ABC):
    """分析器基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def analyze(self, *args, **kwargs) -> Dict[str, Any]:
        """执行分析的抽象方法"""
        pass


class BaseCollector(ABC):
    """数据采集器基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def collect(self, *args, **kwargs) -> Any:
        """执行数据采集的抽象方法"""
        pass


class BaseModel(ABC):
    """模型基类"""
    def __init__(self):
        self.is_trained = False
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def train(self, data: Any, *args, **kwargs):
        """训练模型的抽象方法"""
        pass
        
    @abstractmethod
    def predict(self, data: Any, *args, **kwargs) -> Any:
        """预测的抽象方法"""
        if not self.is_trained:
            raise ValueError(f"{self.__class__.__name__} must be trained before prediction")
        pass


class BaseService(ABC):
    """服务基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """执行服务的抽象方法"""
        pass


class BaseValidator(ABC):
    """验证器基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def validate(self, data: Any) -> bool:
        """验证数据的抽象方法"""
        pass


class BaseProcessor(ABC):
    """处理器基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def process(self, data: Any) -> Any:
        """处理数据的抽象方法"""
        pass


class BaseNotifier(ABC):
    """通知器基类"""
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def send_notification(self, message: str, *args, **kwargs) -> bool:
        """发送通知的抽象方法"""
        pass


class BaseStrategy(ABC):
    """策略基类"""
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.enabled = True
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def execute(self, data: Any) -> Dict[str, Any]:
        """执行策略的抽象方法"""
        pass
        
    def enable(self):
        """启用策略"""
        self.enabled = True
        
    def disable(self):
        """禁用策略"""
        self.enabled = False