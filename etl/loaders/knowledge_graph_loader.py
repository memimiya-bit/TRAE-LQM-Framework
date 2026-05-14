"""知识图谱加载器"""
from typing import Dict, Any, List
from .base_loader import BaseLoader

class KnowledgeGraphLoader(BaseLoader):
    """加载数据到知识图谱"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.graph_store = {}
    
    def _connect(self):
        """连接到知识图谱存储"""
        self.graph_store = {}
    
    def load(self, data: List[Dict[str, Any]]) -> int:
        """加载数据到知识图谱"""
        if not data:
            return 0
        
        self._connect()
        
        try:
            for record in data:
                # 解析实体和关系
                if 'entity_id' in record:
                    entity_id = record['entity_id']
                    if entity_id not in self.graph_store:
                        self.graph_store[entity_id] = {
                            'attributes': {},
                            'relations': []
                        }
                    
                    # 添加属性
                    for key, value in record.items():
                        if key not in ['entity_id', 'entity_name', 'relations']:
                            self.graph_store[entity_id]['attributes'][key] = value
                    
                    # 添加关系
                    if 'relations' in record:
                        self.graph_store[entity_id]['relations'].extend(record['relations'])
            
            return len(data)
        except Exception as e:
            print(f"Error loading to knowledge graph: {e}")
            return 0
    
    def close(self):
        """关闭连接"""
        self.graph_store = {}
