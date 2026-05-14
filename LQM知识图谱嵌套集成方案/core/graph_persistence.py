"""知识图谱持久化模块"""
import json
import os
from typing import Dict, Any
from datetime import datetime
from LQM知识图谱嵌套集成方案.core.knowledge_graph import (
    KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
)

class GraphPersistence:
    """图存储持久化管理器"""
    
    def __init__(self, storage_path: str = "./data/graph"):
        self.storage_path = storage_path
        self._ensure_storage()
    
    def _ensure_storage(self):
        """确保存储目录存在"""
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)
    
    def _entity_to_dict(self, entity: KnowledgeEntity) -> Dict[str, Any]:
        """将实体转换为字典"""
        return {
            "entity_id": entity.entity_id,
            "entity_type": entity.entity_type.value,
            "name": entity.name,
            "properties": entity.properties,
            "metadata": entity.metadata,
            "created_at": entity.created_at.isoformat(),
            "updated_at": entity.updated_at.isoformat(),
            "confidence": entity.confidence,
            "source": entity.source
        }
    
    def _dict_to_entity(self, data: Dict[str, Any]) -> KnowledgeEntity:
        """从字典还原实体"""
        entity = KnowledgeEntity(
            entity_id=data["entity_id"],
            entity_type=EntityType(data["entity_type"]),
            name=data["name"],
            properties=data.get("properties", {}),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            confidence=data.get("confidence", 1.0),
            source=data.get("source", "system")
        )
        return entity
    
    def _relation_to_dict(self, relation: KnowledgeRelation) -> Dict[str, Any]:
        """将关系转换为字典"""
        return {
            "relation_id": relation.relation_id,
            "relation_type": relation.relation_type.value,
            "source_entity_id": relation.source_entity_id,
            "target_entity_id": relation.target_entity_id,
            "properties": relation.properties,
            "metadata": relation.metadata,
            "created_at": relation.created_at.isoformat(),
            "updated_at": relation.updated_at.isoformat(),
            "confidence": relation.confidence,
            "strength": relation.strength
        }
    
    def _dict_to_relation(self, data: Dict[str, Any]) -> KnowledgeRelation:
        """从字典还原关系"""
        relation = KnowledgeRelation(
            relation_id=data["relation_id"],
            relation_type=RelationType(data["relation_type"]),
            source_entity_id=data["source_entity_id"],
            target_entity_id=data["target_entity_id"],
            properties=data.get("properties", {}),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            confidence=data.get("confidence", 1.0),
            strength=data.get("strength", 1.0)
        )
        return relation
    
    def save_graph(self, graph: KnowledgeGraph, filename: str = "knowledge_graph.json") -> bool:
        """保存知识图谱到文件"""
        try:
            data = {
                "version": "1.0",
                "saved_at": datetime.now().isoformat(),
                "entities": [self._entity_to_dict(e) for e in graph.entities.values()],
                "relations": [self._relation_to_dict(r) for r in graph.relations.values()]
            }
            
            file_path = os.path.join(self.storage_path, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存图谱失败: {e}")
            return False
    
    def load_graph(self, filename: str = "knowledge_graph.json") -> KnowledgeGraph:
        """从文件加载知识图谱"""
        graph = KnowledgeGraph()
        file_path = os.path.join(self.storage_path, filename)
        
        if not os.path.exists(file_path):
            return graph
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # 加载实体
            for entity_data in data.get("entities", []):
                entity = self._dict_to_entity(entity_data)
                graph.add_entity(entity)
            
            # 加载关系
            for relation_data in data.get("relations", []):
                relation = self._dict_to_relation(relation_data)
                graph.add_relation(relation)
            
            return graph
        except Exception as e:
            print(f"加载图谱失败: {e}")
            return graph
    
    def export_to_neo4j_cypher(self, graph: KnowledgeGraph, filename: str = "export.cypher") -> bool:
        """导出为Neo4j Cypher格式"""
        try:
            cypher_lines = []
            
            # 创建节点
            for entity in graph.entities.values():
                props = []
                for key, value in entity.properties.items():
                    if isinstance(value, str):
                        props.append(f"{key}: '{value}'")
                    else:
                        props.append(f"{key}: {json.dumps(value)}")
                
                props_str = ", ".join(props) if props else ""
                cypher_lines.append(
                    f"CREATE (:{entity.entity_type.value} {{id: '{entity.entity_id}', name: '{entity.name}', {props_str}}})"
                )
            
            # 创建关系
            for relation in graph.relations.values():
                props = []
                for key, value in relation.properties.items():
                    if isinstance(value, str):
                        props.append(f"{key}: '{value}'")
                    else:
                        props.append(f"{key}: {json.dumps(value)}")
                
                props_str = ", ".join(props) if props else ""
                if props_str:
                    cypher_lines.append(
                        f"MATCH (a), (b) WHERE a.id = '{relation.source_entity_id}' AND b.id = '{relation.target_entity_id}' "
                        f"CREATE (a)-[:{relation.relation_type.value} {{{props_str}}}]->(b)"
                    )
                else:
                    cypher_lines.append(
                        f"MATCH (a), (b) WHERE a.id = '{relation.source_entity_id}' AND b.id = '{relation.target_entity_id}' "
                        f"CREATE (a)-[:{relation.relation_type.value}]->(b)"
                    )
            
            file_path = os.path.join(self.storage_path, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(cypher_lines))
            
            return True
        except Exception as e:
            print(f"导出Cypher失败: {e}")
            return False
    
    def save_checkpoint(self, graph: KnowledgeGraph, checkpoint_name: str = None) -> str:
        """保存检查点"""
        if not checkpoint_name:
            checkpoint_name = f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        file_path = os.path.join(self.storage_path, "checkpoints", checkpoint_name)
        checkpoint_dir = os.path.dirname(file_path)
        if not os.path.exists(checkpoint_dir):
            os.makedirs(checkpoint_dir)
        
        data = {
            "version": "1.0",
            "checkpoint_name": checkpoint_name,
            "saved_at": datetime.now().isoformat(),
            "entities": [self._entity_to_dict(e) for e in graph.entities.values()],
            "relations": [self._relation_to_dict(r) for r in graph.relations.values()]
        }
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return checkpoint_name
    
    def list_checkpoints(self) -> list:
        """列出所有检查点"""
        checkpoint_dir = os.path.join(self.storage_path, "checkpoints")
        if not os.path.exists(checkpoint_dir):
            return []
        
        checkpoints = []
        for filename in os.listdir(checkpoint_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(checkpoint_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    checkpoints.append({
                        "name": filename,
                        "saved_at": data.get("saved_at"),
                        "entity_count": len(data.get("entities", []))
                    })
                except:
                    pass
        
        return sorted(checkpoints, key=lambda x: x["saved_at"], reverse=True)
