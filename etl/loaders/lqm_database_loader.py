"""LQM数据库加载器"""
import sqlite3
from typing import Dict, Any, List
from .base_loader import DataLoader


class LQMDatabaseLoader(DataLoader):
    """LQM数据库加载器"""
    
    def __init__(self, db_config: Dict[str, Any]):
        super().__init__(db_config)
        self.connection = None
    
    def connect(self):
        """建立数据库连接"""
        self.connection = sqlite3.connect(self.config['path'])
        self.connection.row_factory = sqlite3.Row
    
    def create_table(self, table_name: str, schema: Dict[str, str]):
        """创建表"""
        columns = ', '.join([f"{col} {dtype}" for col, dtype in schema.items()])
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns})"
        
        cursor = self.connection.cursor()
        cursor.execute(query)
        self.connection.commit()
    
    def load(self, data: List[Dict[str, Any]], table_name: str = None) -> bool:
        """加载数据到表"""
        if not data:
            return True
        
        if table_name is None:
            table_name = self.config.get('table_name', '')
        
        if not table_name:
            return False
        
        cursor = self.connection.cursor()
        columns = ', '.join(data[0].keys())
        placeholders = ', '.join(['?' for _ in data[0]])
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        try:
            cursor.executemany(query, [tuple(item.values()) for item in data])
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Load failed: {e}")
            return False
    
    def batch_load(self, data_batches: List[List[Dict[str, Any]]],
                   table_name: str = None) -> List[bool]:
        """批量加载"""
        results = []
        for batch in data_batches:
            results.append(self.load(batch, table_name))
        return results
    
    def close(self):
        """关闭连接"""
        if self.connection:
            self.connection.close()