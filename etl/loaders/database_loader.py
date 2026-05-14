"""数据库加载器"""
import sqlite3
import mysql.connector
from typing import Dict, Any, List
from .base_loader import BaseLoader

class DatabaseLoader(BaseLoader):
    """加载数据到数据库"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.connection = None
    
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
        if self.connection:
            self.connection.close()
    
    def load(self, data: List[Dict[str, Any]]) -> int:
        """加载数据到数据库"""
        if not data:
            return 0
        
        self._connect()
        try:
            table_name = self.config.get('table_name', '')
            
            if not table_name:
                return 0
            
            columns = list(data[0].keys())
            placeholders = ', '.join(['?' for _ in columns])
            column_names = ', '.join(columns)
            
            query = f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})"
            
            cursor = self.connection.cursor()
            
            if self.config.get('db_type') == 'mysql':
                for record in data:
                    values = [record[col] for col in columns]
                    cursor.execute(query, values)
            else:
                values_list = [[record[col] for col in columns] for record in data]
                cursor.executemany(query, values_list)
            
            self.connection.commit()
            return len(data)
        finally:
            self._disconnect()
