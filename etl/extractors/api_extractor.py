"""API提取器"""
import asyncio
import aiohttp
from typing import Dict, Any, List
from .base_extractor import BaseExtractor

class APIExtractor(BaseExtractor):
    """从API提取数据"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.session = None
    
    async def _create_session(self):
        """创建异步HTTP会话"""
        timeout = aiohttp.ClientTimeout(total=self.config.get('timeout', 30))
        self.session = aiohttp.ClientSession(timeout=timeout)
    
    async def _close_session(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
    
    async def extract(self) -> List[Dict[str, Any]]:
        """异步从API提取数据"""
        await self._create_session()
        try:
            url = self.config.get('url', '')
            method = self.config.get('method', 'GET').upper()
            params = self.config.get('params', {})
            headers = self.config.get('headers', {})
            body = self.config.get('body', {})
            
            async with self.session.request(method, url, params=params, headers=headers, json=body) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return []
        finally:
            await self._close_session()
    
    def validate(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """验证数据"""
        required_fields = self.config.get('required_fields', [])
        validated = []
        
        for record in data:
            if isinstance(record, dict) and all(field in record for field in required_fields):
                validated.append(record)
        
        return validated
