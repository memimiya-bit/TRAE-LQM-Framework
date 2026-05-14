"""数据库提取器"""
import sqlite3
import mysql.connector
from typing import Dict, Any, List, Generator
from .base_extractor import DataExtractor


class DatabaseExtractor(DataExtractor):
    """数据库提取器"""
    
    def __init__(self, connection_config: Dict[str, Any], query: str = None, batch_size: int = 1000):
        super().__init__(connection_config)
        self.query = query or connection_config.get('query', '')
        self.batch_size = batch_size
        self.connection = None
    
    def connect(self):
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
    
    def _execute_query(self, query: str, params: List = None) -> List[Dict[str, Any]]:
        """执行查询并返回结果"""
        params = params or []
        
        if self.config.get('db_type') == 'mysql':
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params)
            return cursor.fetchall()
        else:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            columns = [desc[0] for desc in cursor.description]
            results = cursor.fetchall()
            return [dict(zip(columns, row)) for row in results]
    
    def extract(self) -> Generator[List[Dict[str, Any]], None, None]:
        """从数据库提取数据（支持批量处理）"""
        self.connect()
        try:
            results = []
            offset = 0
            
            while True:
                if self.config.get('db_type') == 'mysql':
                    batch_query = f"{self.query} LIMIT {self.batch_size} OFFSET {offset}"
                else:
                    batch_query = f"{self.query} LIMIT {offset}, {self.batch_size}"
                
                batch_data = self._execute_query(batch_query)
                
                if not batch_data:
                    break
                
                results.extend(batch_data)
                offset += self.batch_size
                
                # 批量处理，避免内存溢出
                if len(results) >= 10000:
                    yield results
                    results = []
            
            if results:
                yield results
        finally:
            self._disconnect()
    
    def validate(self, data: Dict[str, Any]) -> bool:
        """验证数据完整性"""
        required_fields = self.config.get('required_fields', [])
        return all(field in data for field in required_fields)