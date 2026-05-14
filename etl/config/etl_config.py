"""ETL管道配置模块"""
import os
from typing import Dict, Any

class ETLConfig:
    """ETL配置管理类"""
    
    def __init__(self, config_path: str = None):
        self.config = {}
        if config_path and os.path.exists(config_path):
            self._load_config(config_path)
    
    def _load_config(self, config_path: str):
        """加载配置文件"""
        import json
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
    
    def get_extractor_config(self, name: str) -> Dict[str, Any]:
        """获取提取器配置"""
        return self.config.get('extractors', {}).get(name, {})
    
    def get_transformer_config(self, name: str) -> Dict[str, Any]:
        """获取转换器配置"""
        return self.config.get('transformers', {}).get(name, {})
    
    def get_loader_config(self, name: str) -> Dict[str, Any]:
        """获取加载器配置"""
        return self.config.get('loaders', {}).get(name, {})
    
    def get_pipeline_config(self, name: str) -> Dict[str, Any]:
        """获取管道配置"""
        return self.config.get('pipelines', {}).get(name, {})
    
    def set(self, key: str, value: Any):
        """设置配置"""
        self.config[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置"""
        return self.config.get(key, default)

# 默认配置
DEFAULT_CONFIG = {
    "extractors": {
        "database": {
            "type": "database",
            "db_type": "sqlite",
            "database": "example.db",
            "query": "",
            "required_fields": []
        },
        "file": {
            "type": "file",
            "file_path": "",
            "file_type": "json",
            "min_rows": 0
        }
    },
    "transformers": {
        "data_cleaner": {
            "type": "data_cleaner",
            "drop_null": False,
            "default_null_value": None,
            "remove_special_chars": False
        },
        "field_mapper": {
            "type": "field_mapper",
            "field_mapping": {},
            "keep_original": False
        }
    },
    "loaders": {
        "database": {
            "type": "database",
            "db_type": "sqlite",
            "database": "example.db",
            "table_name": ""
        },
        "file": {
            "type": "file",
            "file_path": "",
            "file_type": "json",
            "mode": "w"
        }
    },
    "pipelines": {
        "default": {
            "extractor": "database",
            "transformers": ["data_cleaner"],
            "loader": "database",
            "batch_size": 100,
            "error_handling": "continue"
        }
    }
}
