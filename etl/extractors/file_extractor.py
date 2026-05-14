"""文件提取器"""
import json
import csv
from typing import Dict, Any, List
from .base_extractor import DataExtractor


class FileExtractor(DataExtractor):
    """文件提取器"""
    
    def __init__(self, file_path: str = None, file_format: str = 'json', config: Dict[str, Any] = None):
        if config is None:
            config = {}
        if file_path:
            config['file_path'] = file_path
        if file_format:
            config['file_format'] = file_format
        super().__init__(config)
    
    def extract(self) -> List[Dict[str, Any]]:
        """从文件提取数据"""
        file_path = self.config.get('file_path', '')
        file_format = self.config.get('file_format', 'json')
        
        if not file_path:
            return []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            if file_format == 'json':
                return json.load(f)
            elif file_format == 'csv':
                reader = csv.DictReader(f)
                return list(reader)
            elif file_format == 'txt':
                lines = f.readlines()
                return [{'line': line.strip()} for line in lines]
        
        return []
    
    def validate(self, data: Dict[str, Any]) -> bool:
        """验证文件数据格式"""
        return isinstance(data, dict)