"""知识图谱转换器"""
import re
from typing import Dict, Any, List
from .base_transformer import BaseTransformer


class KnowledgeGraphTransformer(BaseTransformer):
    """知识图谱转换器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.entities = []
        self.relationships = []
    
    def extract_entities(self, text: str, entity_types: List[str]) -> List[Dict[str, Any]]:
        """实体抽取"""
        entities = []
        
        for entity_type in entity_types:
            if entity_type == 'person':
                pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
                matches = re.findall(pattern, text)
                for match in matches:
                    entities.append({
                        'type': 'person',
                        'value': match,
                        'confidence': 0.8
                    })
            elif entity_type == 'organization':
                pattern = r'([A-Z][a-z]+(?:\s+Inc\.|Corp\.|LLC)?)'
                matches = re.findall(pattern, text)
                for match in matches:
                    entities.append({
                        'type': 'organization',
                        'value': match,
                        'confidence': 0.7
                    })
            elif entity_type == 'date':
                pattern = r'(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})'
                matches = re.findall(pattern, text)
                for match in matches:
                    entities.append({
                        'type': 'date',
                        'value': match,
                        'confidence': 0.9
                    })
            elif entity_type == 'location':
                pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+City|Town|Village)?)'
                matches = re.findall(pattern, text)
                for match in matches:
                    entities.append({
                        'type': 'location',
                        'value': match,
                        'confidence': 0.6
                    })
        
        return entities
    
    def extract_relationships(self, entities: List[Dict[str, Any]],
                             text: str) -> List[Dict[str, Any]]:
        """关系抽取"""
        relationships = []
        
        for i, entity1 in enumerate(entities):
            for j, entity2 in enumerate(entities[i+1:], i+1):
                if self._check_relationship(entity1, entity2, text):
                    relationships.append({
                        'source': entity1['value'],
                        'target': entity2['value'],
                        'type': 'related_to',
                        'confidence': 0.6
                    })
        
        return relationships
    
    def _check_relationship(self, entity1: Dict[str, Any],
                           entity2: Dict[str, Any], text: str) -> bool:
        """检查两个实体是否存在关系"""
        pos1 = text.find(entity1['value'])
        pos2 = text.find(entity2['value'])
        
        return abs(pos1 - pos2) < 100 if pos1 != -1 and pos2 != -1 else False
    
    def generate_triples(self, data: List[Dict[str, Any]]) -> List[tuple]:
        """生成三元组"""
        triples = []
        entity_types = self.config.get('entity_types', ['person', 'organization'])
        
        for item in data:
            text = item.get('content', '') or item.get('text', '') or str(item)
            entities = self.extract_entities(text, entity_types)
            relationships = self.extract_relationships(entities, text)
            
            for entity in entities:
                triples.append((
                    entity['value'],
                    'type',
                    entity['type']
                ))
            
            for rel in relationships:
                triples.append((
                    rel['source'],
                    rel['type'],
                    rel['target']
                ))
        
        return triples
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """转换数据为知识图谱格式"""
        triples = self.generate_triples(data)
        
        result = []
        for triple in triples:
            result.append({
                'subject': triple[0],
                'predicate': triple[1],
                'object': triple[2]
            })
        
        return result