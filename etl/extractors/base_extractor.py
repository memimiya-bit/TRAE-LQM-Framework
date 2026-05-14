"""数据提取器抽象基类"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime


class DataExtractor(ABC):
    """抽象提取器基类"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    @abstractmethod
    def extract(self) -> List[Dict[str, Any]]:
        """提取数据"""
        pass
    
    @abstractmethod
    def validate(self, data: Dict[str, Any]) -> bool:
        """数据验证"""
        pass
    
    def extract_and_validate(self) -> List[Dict[str, Any]]:
        """提取并验证数据"""
        raw_data = self.extract()
        return [item for item in raw_data if self.validate(item)]