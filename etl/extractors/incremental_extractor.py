"""增量提取器"""
import sqlite3
import mysql.connector
from typing import Dict, Any, List
from .base_extractor import BaseExtractor

class IncrementalExtractor(BaseExtractor):
    """增量数据提取器"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.connection = None
        self.last_sync_time = None
        self.cursor = None
    
    def _connect(self):
        """建立数据库连接"""
        db_type = self.config.get('db_type', 'sqlite')
        
        if db_type == 'mysql':
            self.connection = mysql.connector.connect(
                host=self.config.get('host', 'localhost'),
                port=self.config.get('port', 3306),
                user=self.config.get('user', 'root'),
                password=self.config.get('password', ''),
                database=self.config.get('database', '')
            )
        else:
            self.connection = sqlite3.connect(
                self.config.get('database', 'example.db')
            )
    
    def _disconnect(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def _get_last_sync_time(self) -> str:
        """获取上次同步时间"""
        # 从配置或状态文件获取上次同步时间
        return self.config.get('last_sync_time', '1970-01-01 00:00:00')
    
    def _update_last_sync_time(self, timestamp: str):
        """更新上次同步时间"""
        self.last_sync_time = timestamp
        # 可以保存到状态文件或数据库
        if 'state_file' in self.config:
            import json
            with open(self.config['state_file'], 'w') as f:
                json.dump({'last_sync_time': timestamp}, f)
    
    def extract(self) -> List[Dict[str, Any]]:
        """增量提取数据"""
        self._connect()
        try:
            # 获取增量字段和上次同步时间
            incremental_field = self.config.get('incremental_field', 'updated_at')
            last_sync = self._get_last_sync_time()
            
            # 构建增量查询
            query = self.config.get('query', '')
            
            if incremental_field and last_sync:
                if query:
                    # 如果已有查询，添加增量条件
                    query += f" WHERE {incremental_field} > '{last_sync}'"
                else:
                    # 构建默认增量查询
                    table_name = self.config.get('table_name', '')
                    query = f"SELECT * FROM {table_name} WHERE {incremental_field} > '{last_sync}'"
            
            params = self.config.get('params', [])
            
            if self.config.get('db_type') == 'mysql':
                self.cursor = self.connection.cursor(dictionary=True)
            else:
                self.cursor = self.connection.cursor()
            
            self.cursor.execute(query, params)
            
            if self.config.get('db_type') == 'mysql':
                results = self.cursor.fetchall()
            else:
                columns = [desc[0] for desc in self.cursor.description]
                results = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
            
            # 更新同步时间为当前最大时间戳
            if results:
                max_timestamp = max(record.get(incremental_field, '') for record in results)
                if max_timestamp:
                    self._update_last_sync_time(max_timestamp)
            
            return results
        finally:
            self._disconnect()
    
    def validate(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """验证数据"""
        required_fields = self.config.get('required_fields', [])
        validated = []
        
        for record in data:
            if all(field in record for field in required_fields):
                validated.append(record)
        
        return validated
