"""基础转换器抽象类"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Callable
import pandas as pd


class BaseTransformer(ABC):
    """所有转换器的基类"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    @abstractmethod
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """转换数据"""
        pass
    
    def chain(self, *transformers: 'BaseTransformer') -> 'BaseTransformer':
        """链式调用多个转换器"""
        return ChainedTransformer([self, *transformers])


class ChainedTransformer(BaseTransformer):
    """链式转换器"""
    
    def __init__(self, transformers: List[BaseTransformer]):
        super().__init__()
        self.transformers = transformers
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """依次应用所有转换器"""
        result = data
        for transformer in self.transformers:
            result = transformer.transform(result)
        return result


class DataTransformer(BaseTransformer):
    """数据转换器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.transformations = []
    
    def add_transformation(self, func: Callable[[pd.DataFrame], pd.DataFrame]):
        """添加转换函数"""
        self.transformations.append(func)
        return self
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """数据清洗"""
        # 处理缺失值
        df = df.dropna(how='all')
        
        # 去重
        df = df.drop_duplicates()
        
        # 标准化数据类型
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    df[col] = pd.to_numeric(df[col], errors='ignore')
                except:
                    pass
        
        return df
    
    def normalize_text(self, df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """文本标准化"""
        for col in columns:
            if col in df.columns:
                df[col] = df[col].str.strip()
                df[col] = df[col].str.lower()
                df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
        
        return df
    
    def enrich_data(self, df: pd.DataFrame, enrichment_rules: Dict[str, Any]) -> pd.DataFrame:
        """数据增强"""
        for rule_name, rule_config in enrichment_rules.items():
            if rule_config['type'] == 'lookup':
                lookup_table = rule_config['table']
                df = df.merge(lookup_table, on=rule_config['key'], how='left')
            elif rule_config['type'] == 'calculate':
                df[rule_config['output']] = df.eval(rule_config['expression'])
        
        return df
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """执行所有转换"""
        df = pd.DataFrame(data)
        
        # 应用内置清洗
        df = self.clean_data(df)
        
        # 应用文本标准化
        text_cols = self.config.get('text_columns', [])
        if text_cols:
            df = self.normalize_text(df, text_cols)
        
        # 应用数据增强
        enrichment_rules = self.config.get('enrichment_rules', {})
        if enrichment_rules:
            df = self.enrich_data(df, enrichment_rules)
        
        # 应用所有自定义转换函数
        for transform_func in self.transformations:
            df = transform_func(df)
        
        return df.to_dict('records')