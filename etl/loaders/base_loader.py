"""数据加载器抽象基类"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List


class DataLoader(ABC):
    """抽象加载器基类"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    @abstractmethod
    def load(self, data: List[Dict[str, Any]]) -> bool:
        """加载数据"""
        pass
    
    @abstractmethod
    def batch_load(self, data_batches: List[List[Dict[str, Any]]]) -> List[bool]:
        """批量加载数据"""
        pass