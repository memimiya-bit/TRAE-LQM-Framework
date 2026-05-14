from typing import Dict, List, Any, Optional
from datetime import datetime
from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType


class DiagnosisPatternMatcher:
    """诊断模式匹配器"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
    
    def find_matching_patterns(self, anomaly_entity: KnowledgeEntity) -> List[Dict[str, Any]]:
        """查找匹配的诊断模式"""
        patterns = []
        
        anomaly_type = anomaly_entity.properties.get('type', '')
        
        root_causes = self.knowledge_graph.get_entities_by_type(EntityType.ROOT_CAUSE)
        
        for cause in root_causes:
            # 检查是否有匹配的异常类型
            related_anomalies = cause.properties.get('related_anomalies', [])
            if anomaly_type in related_anomalies:
                similarity = self._calculate_pattern_similarity(anomaly_entity, cause)
                
                patterns.append({
                    'root_cause': cause,
                    'similarity': similarity,
                    'historical_success': cause.properties.get('success_rate', 0.0),
                    'solutions': cause.properties.get('solutions', [])
                })
        
        patterns.sort(key=lambda x: x['similarity'] * x['historical_success'], reverse=True)
        
        return patterns[:5]
    
    def _calculate_pattern_similarity(self, anomaly: KnowledgeEntity, root_cause: KnowledgeEntity) -> float:
        """计算模式相似度"""
        anomaly_tags = set(anomaly.properties.get('tags', []))
        cause_tags = set(root_cause.properties.get('tags', []))
        
        if not anomaly_tags or not cause_tags:
            return 0.5
        
        intersection = anomaly_tags.intersection(cause_tags)
        union = anomaly_tags.union(cause_tags)
        
        return len(intersection) / len(union) if union else 0.0


class DiagnosisKnowledgeGraph:
    """问题诊断图谱"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.pattern_matcher = DiagnosisPatternMatcher(knowledge_graph)
    
    def record_anomaly(self, anomaly_data: Dict[str, Any]) -> KnowledgeEntity:
        """记录异常"""
        anomaly_entity = KnowledgeEntity(
            entity_type=EntityType.ANOMALY,
            name=f"anomaly_{anomaly_data.get('type', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            properties={
                'type': anomaly_data.get('type'),
                'severity': anomaly_data.get('severity', 'medium'),
                'message': anomaly_data.get('message'),
                'timestamp': anomaly_data.get('timestamp', datetime.now().isoformat()),
                'source': anomaly_data.get('source'),
                'metrics': anomaly_data.get('metrics', {}),
                'tags': anomaly_data.get('tags', [])
            },
            confidence=anomaly_data.get('confidence', 1.0)
        )
        
        self.knowledge_graph.add_entity(anomaly_entity)
        
        # 关联到相关服务
        if 'source_service' in anomaly_data:
            service = self.knowledge_graph.get_entity_by_name(anomaly_data['source_service'], EntityType.SERVICE)
            if service:
                self.knowledge_graph.add_relation(KnowledgeRelation(
                    relation_type=RelationType.CAUSES,
                    source_entity_id=service.entity_id,
                    target_entity_id=anomaly_entity.entity_id,
                    properties={'discovered_at': datetime.now().isoformat()}
                ))
        
        return anomaly_entity
    
    def diagnose_anomaly(self, anomaly_entity: KnowledgeEntity) -> Dict[str, Any]:
        """诊断异常"""
        patterns = self.pattern_matcher.find_matching_patterns(anomaly_entity)
        
        if patterns:
            best_match = patterns[0]
            
            diagnosis_result = {
                'anomaly_id': anomaly_entity.entity_id,
                'anomaly_type': anomaly_entity.properties.get('type'),
                'diagnosis_status': 'identified',
                'confidence': best_match['similarity'] * best_match['historical_success'],
                'root_cause': {
                    'entity_id': best_match['root_cause'].entity_id,
                    'name': best_match['root_cause'].name,
                    'description': best_match['root_cause'].properties.get('description'),
                    'similarity': best_match['similarity'],
                    'historical_success': best_match['historical_success']
                },
                'recommended_solutions': best_match['solutions'],
                'alternative_causes': [{
                    'name': p['root_cause'].name,
                    'confidence': p['similarity'] * p['historical_success']
                } for p in patterns[1:]]
            }
        else:
            diagnosis_result = {
                'anomaly_id': anomaly_entity.entity_id,
                'anomaly_type': anomaly_entity.properties.get('type'),
                'diagnosis_status': 'unknown',
                'confidence': 0.0,
                'root_cause': None,
                'recommended_solutions': [],
                'alternative_causes': []
            }
        
        # 记录诊断结果到知识图谱
        if diagnosis_result['diagnosis_status'] == 'identified':
            root_cause_entity = self.knowledge_graph.get_entity(diagnosis_result['root_cause']['entity_id'])
            if root_cause_entity:
                self.knowledge_graph.add_relation(KnowledgeRelation(
                    relation_type=RelationType.CAUSES,
                    source_entity_id=root_cause_entity.entity_id,
                    target_entity_id=anomaly_entity.entity_id,
                    properties={
                        'confidence': diagnosis_result['confidence'],
                        'diagnosed_at': datetime.now().isoformat()
                    }
                ))
        
        return diagnosis_result
    
    def get_diagnosis_history(self, service_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取诊断历史"""
        anomalies = self.knowledge_graph.get_entities_by_type(EntityType.ANOMALY)
        
        history = []
        
        for anomaly in anomalies:
            if service_name:
                source_service = anomaly.properties.get('source_service')
                if source_service != service_name:
                    continue
            
            # 查找关联的根因
            root_cause_relations = []
            for relation in self.knowledge_graph.relations.values():
                if relation.target_entity_id == anomaly.entity_id and relation.relation_type == RelationType.CAUSES:
                    root_cause = self.knowledge_graph.get_entity(relation.source_entity_id)
                    if root_cause and root_cause.entity_type == EntityType.ROOT_CAUSE:
                        root_cause_relations.append({
                            'name': root_cause.name,
                            'confidence': relation.confidence
                        })
            
            history.append({
                'anomaly_id': anomaly.entity_id,
                'type': anomaly.properties.get('type'),
                'severity': anomaly.properties.get('severity'),
                'timestamp': anomaly.properties.get('timestamp'),
                'source': anomaly.properties.get('source'),
                'root_causes': root_cause_relations,
                'confidence': anomaly.confidence
            })
        
        history.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return history
    
    def learn_from_diagnosis(self, anomaly_entity: KnowledgeEntity, root_cause_name: str, success: bool):
        """从诊断中学习"""
        root_cause = self.knowledge_graph.get_entity_by_name(root_cause_name, EntityType.ROOT_CAUSE)
        
        if root_cause:
            # 更新成功率
            current_success = root_cause.properties.get('success_rate', 0.0)
            diagnosis_count = root_cause.properties.get('diagnosis_count', 0)
            
            new_count = diagnosis_count + 1
            new_success_rate = (current_success * diagnosis_count + (1.0 if success else 0.0)) / new_count
            
            root_cause.properties['success_rate'] = new_success_rate
            root_cause.properties['diagnosis_count'] = new_count
            root_cause.confidence = min(1.0, root_cause.confidence + 0.05 if success else root_cause.confidence - 0.05)
            root_cause.updated_at = datetime.now()
            
            # 添加新的关联标签
            anomaly_tags = anomaly_entity.properties.get('tags', [])
            cause_tags = set(root_cause.properties.get('tags', []))
            for tag in anomaly_tags:
                cause_tags.add(tag)
            root_cause.properties['tags'] = list(cause_tags)
        else:
            # 创建新的根因实体
            new_root_cause = KnowledgeEntity(
                entity_type=EntityType.ROOT_CAUSE,
                name=root_cause_name,
                properties={
                    'success_rate': 1.0 if success else 0.0,
                    'diagnosis_count': 1,
                    'tags': anomaly_entity.properties.get('tags', []),
                    'description': f"自动发现的根因: {root_cause_name}",
                    'solutions': []
                },
                confidence=0.7
            )
            self.knowledge_graph.add_entity(new_root_cause)
            
            # 创建关系
            self.knowledge_graph.add_relation(KnowledgeRelation(
                relation_type=RelationType.CAUSES,
                source_entity_id=new_root_cause.entity_id,
                target_entity_id=anomaly_entity.entity_id,
                properties={'learned_from_diagnosis': True}
            ))