"""字段映射转换器"""
from typing import Dict, Any, List
from .base_transformer import BaseTransformer

class FieldMapper(BaseTransformer):
    """字段映射转换器"""
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """映射字段"""
        field_mapping = self.config.get('field_mapping', {})
        keep_original = self.config.get('keep_original', False)
        
        mapped = []
        
        for record in data:
            new_record = {}
            
            if keep_original:
                new_record.update(record)
            
            for old_field, new_field in field_mapping.items():
                if old_field in record:
                    new_record[new_field] = record[old_field]
            
            mapped.append(new_record)
        
        return mapped
