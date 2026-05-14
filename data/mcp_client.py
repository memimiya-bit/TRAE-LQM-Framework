"""MCP客户端模块 - 用于连接MCP服务器"""
import os
import json
from typing import Optional, Dict, Any, List
from utils.logger import logger
from config.settings import settings

class MCPClient:
    """MCP协议客户端"""
    
    def __init__(self):
        self._mcp_config = self._load_mcp_config()
        self._is_connected = False
    
    def _load_mcp_config(self) -> Dict[str, Any]:
        """加载MCP配置文件"""
        config_path = os.path.join(os.path.dirname(__file__), "../config/mcp_config.json")
        
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            logger.warning("MCP配置文件不存在，使用默认配置")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认MCP配置"""
        return {
            "mcpServers": {
                "sqlite": {
                    "command": "sqlite_mcp_serve",
                    "args": [],
                    "env": {
                        "SQLITE_PATH": "./data/example_db.sqlite"
                    }
                }
            },
            "connectionPool": {
                "maxConnections": 10,
                "minConnections": 2,
                "idleTimeout": 300,
                "connectionTimeout": 10
            }
        }
    
    def get_server_config(self, server_name: str) -> Optional[Dict[str, Any]]:
        """获取指定MCP服务器配置"""
        return self._mcp_config.get("mcpServers", {}).get(server_name)
    
    def get_active_server(self) -> str:
        """获取当前激活的数据库服务器"""
        db_type = settings.DB_TYPE.lower()
        if db_type in self._mcp_config.get("mcpServers", {}):
            return db_type
        return "sqlite"
    
    def build_connection_string(self) -> str:
        """构建数据库连接字符串"""
        server_name = self.get_active_server()
        server_config = self.get_server_config(server_name)
        
        if not server_config:
            logger.error(f"MCP服务器配置不存在: {server_name}")
            return settings.database_url
        
        # 替换环境变量
        env = server_config.get("env", {})
        for key, value in env.items():
            if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                env_var = value[2:-1]
                env[key] = os.getenv(env_var, value)
        
        if server_name == "mysql":
            return f"mysql+pymysql://{env.get('MYSQL_USER')}:{env.get('MYSQL_PASSWORD')}@{env.get('MYSQL_HOST')}:{env.get('MYSQL_PORT')}/{env.get('MYSQL_DATABASE')}"
        elif server_name == "sqlite":
            return f"sqlite:///{env.get('SQLITE_PATH', './data/example_db.sqlite')}"
        else:
            return settings.database_url
    
    def get_connection_pool_config(self) -> Dict[str, Any]:
        """获取连接池配置"""
        return self._mcp_config.get("connectionPool", {})
    
    def validate_config(self) -> bool:
        """验证MCP配置"""
        try:
            server_name = self.get_active_server()
            server_config = self.get_server_config(server_name)
            
            if not server_config:
                logger.error(f"MCP服务器配置缺失: {server_name}")
                return False
            
            if "command" not in server_config:
                logger.error("MCP服务器配置缺少command字段")
                return False
            
            logger.info(f"MCP配置验证通过，当前服务器: {server_name}")
            return True
        except Exception as e:
            logger.error(f"MCP配置验证失败: {e}")
            return False
    
    def start_mcp_server(self) -> bool:
        """启动MCP服务器（预留接口）"""
        server_name = self.get_active_server()
        server_config = self.get_server_config(server_name)
        
        if not server_config:
            logger.error("无法启动MCP服务器，配置缺失")
            return False
        
        logger.info(f"准备启动MCP服务器: {server_name}")
        logger.info(f"命令: {server_config.get('command')}")
        logger.info(f"参数: {server_config.get('args', [])}")
        logger.info(f"环境变量: {server_config.get('env', {})}")
        
        # 在实际部署中，这里会启动MCP服务器进程
        # 目前我们使用内置的SQLite连接作为备用方案
        self._is_connected = True
        logger.info("MCP服务器启动成功（使用内置SQLite连接）")
        return True
    
    @property
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self._is_connected

# 创建全局MCP客户端实例
mcp_client = MCPClient()
