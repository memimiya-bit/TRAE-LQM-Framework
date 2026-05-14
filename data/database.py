"""数据库连接模块 - 使用SQLAlchemy连接池"""
import os
from typing import Optional, Any, Dict, List
from utils.logger import logger
from config.settings import settings
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool, NullPool
from sqlalchemy.exc import SQLAlchemyError

class DatabaseManager:
    """数据库管理器 - 支持连接池"""
    
    _instance = None
    _engine = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_engine()
        return cls._instance
    
    def _init_engine(self):
        """初始化数据库引擎"""
        try:
            if settings.DB_TYPE == "sqlite":
                self._engine = create_engine(
                    settings.database_url,
                    poolclass=NullPool,
                    connect_args={"check_same_thread": False},
                    echo=False
                )
            else:
                self._engine = create_engine(
                    settings.database_url,
                    poolclass=QueuePool,
                    pool_size=10,
                    max_overflow=20,
                    pool_recycle=3600,
                    pool_pre_ping=True,
                    echo=False
                )
            logger.info(f"数据库引擎初始化成功 (类型: {settings.DB_TYPE})")
            self._initialize_tables()
        except Exception as e:
            logger.error(f"数据库引擎初始化失败: {e}")
            raise
    
    def _initialize_tables(self):
        """初始化数据库表结构"""
        create_tables_sql = '''
            -- 用户表
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- 产品表
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                price REAL DEFAULT 0,
                description TEXT,
                stock INTEGER DEFAULT 0,
                status TEXT DEFAULT 'available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- 订单表
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL DEFAULT 0,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            
            -- 任务表
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'todo',
                priority TEXT DEFAULT 'medium',
                assignee_id INTEGER,
                due_date TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assignee_id) REFERENCES users(id)
            );
        '''
        
        try:
            with self._engine.connect() as conn:
                for statement in create_tables_sql.split(';'):
                    statement = statement.strip()
                    if statement:
                        conn.execute(text(statement))
                conn.commit()
            logger.info("数据库表初始化完成")
        except SQLAlchemyError as e:
            logger.error(f"数据库表初始化失败: {e}")
            raise
    
    def execute(self, query: str, params: Optional[List[Any]] = None) -> Any:
        """执行SQL查询"""
        try:
            with self._engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                conn.commit()
                return result
        except SQLAlchemyError as e:
            logger.error(f"SQL执行失败: {query}, 错误: {e}")
            raise
    
    def fetch_one(self, query: str, params: Optional[List[Any]] = None) -> Optional[Dict[str, Any]]:
        """查询单条记录"""
        result = self.execute(query, params)
        row = result.first()
        if row:
            return dict(row._mapping)
        return None
    
    def fetch_all(self, query: str, params: Optional[List[Any]] = None) -> List[Dict[str, Any]]:
        """查询多条记录"""
        result = self.execute(query, params)
        rows = result.all()
        return [dict(row._mapping) for row in rows]
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """插入记录并返回ID"""
        columns = ", ".join(data.keys())
        placeholders = ", ".join(f":{k}" for k in data.keys())
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) RETURNING id"
        
        result = self.execute(query, list(data.values()))
        return result.scalar()
    
    def update(self, table: str, data: Dict[str, Any], where_clause: str, where_params: List[Any]) -> int:
        """更新记录"""
        set_clause = ", ".join(f"{k} = :{k}" for k in data.keys())
        query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
        
        result = self.execute(query, {**data, 'where_params': where_params})
        return result.rowcount
    
    def delete(self, table: str, where_clause: str, where_params: List[Any]) -> int:
        """删除记录"""
        query = f"DELETE FROM {table} WHERE {where_clause}"
        
        result = self.execute(query, where_params)
        return result.rowcount
    
    def close(self):
        """关闭连接池"""
        if self._engine:
            self._engine.dispose()
            self._engine = None
            logger.info("数据库连接池已关闭")
    
    def get_pool_status(self) -> Dict[str, Any]:
        """获取连接池状态"""
        if hasattr(self._engine, 'pool'):
            pool = self._engine.pool
            return {
                'pool_size': pool.size(),
                'checked_out': pool.checkedout(),
                'available': pool.available(),
                'overflow': getattr(pool, '_overflow', 0)
            }
        return {}

# 创建全局数据库管理器实例
db = DatabaseManager()
