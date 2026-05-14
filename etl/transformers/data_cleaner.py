"""数据清洗转换器"""
import re
from typing import Dict, Any, List
from .base_transformer import BaseTransformer

class DataCleaner(BaseTransformer):
    """数据清洗转换器"""
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗数据"""
        cleaned = []
        
        for record in data:
            cleaned_record = {}
            
            for key, value in record.items():
                # 去除空白字符
                if isinstance(value, str):
                    value = value.strip()
                
                # 处理空值
                if value in ['', None, 'null', 'undefined']:
                    if self.config.get('drop_null', False):
                        break
                    value = self.config.get('default_null_value', None)
                
                # 移除特殊字符
                if self.config.get('remove_special_chars', False) and isinstance(value, str):
                    value = re.sub(r'[^\w\s]', '', value)
                
                cleaned_record[key] = value
            
            cleaned.append(cleaned_record)
        
        return cleaned
