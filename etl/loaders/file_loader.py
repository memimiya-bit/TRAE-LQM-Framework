"""文件加载器"""
import json
import csv
from typing import Dict, Any, List
from .base_loader import BaseLoader

class FileLoader(BaseLoader):
    """加载数据到文件"""
    
    def load(self, data: List[Dict[str, Any]]) -> int:
        """加载数据到文件"""
        file_path = self.config.get('file_path', '')
        file_type = self.config.get('file_type', 'json')
        mode = self.config.get('mode', 'w')
        
        try:
            with open(file_path, mode, encoding='utf-8') as f:
                if file_type == 'json':
                    if mode == 'a':
                        existing_data = []
                        try:
                            with open(file_path, 'r', encoding='utf-8') as rf:
                                existing_data = json.load(rf)
                        except:
                            pass
                        existing_data.extend(data)
                        json.dump(existing_data, f, ensure_ascii=False, indent=2)
                    else:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                
                elif file_type == 'csv':
                    if data:
                        writer = csv.DictWriter(f, fieldnames=data[0].keys())
                        if mode == 'w':
                            writer.writeheader()
                        writer.writerows(data)
            
            return len(data)
        except Exception as e:
            print(f"Error writing to file: {e}")
            return 0
