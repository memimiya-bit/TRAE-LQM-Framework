from typing import Dict, List, Any, Optional
from datetime import datetime
from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType


class KnowledgeUpdateStrategy:
    """知识更新策略"""

    def __init__(self):
        self.confidence_decay_rate = 0.95
        self.max_entity_age_days = 90
        self.merge_similarity_threshold = 0.85
        self.prune_confidence_threshold = 0.3

    def should_update_entity(self, entity: KnowledgeEntity, new_data: Dict[str, Any]) -> bool:
        """判断是否应该更新实体"""
        if entity.confidence < self.prune_confidence_threshold:
            return False

        entity_age = (datetime.now() - entity.updated_at).days
        if entity_age > self.max_entity_age_days:
            return False

        return True

    def calculate_new_confidence(self, old_confidence: float, new_confidence: float, evidence_count: int) -> float:
        """计算新的置信度"""
        if evidence_count <= 1:
            return new_confidence

        weight = min(1.0, evidence_count / 10)
        decay_factor = pow(self.confidence_decay_rate, evidence_count)

        return old_confidence * decay_factor + new_confidence * (1 - decay_factor) * weight

    def should_merge_entities(self, entity1: KnowledgeEntity, entity2: KnowledgeEntity) -> bool:
        """判断是否应该合并实体"""
        if entity1.entity_type != entity2.entity_type:
            return False

        name_similarity = self._calculate_name_similarity(entity1.name, entity2.name)
        return name_similarity >= self.merge_similarity_threshold

    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """计算名称相似度"""
        words1 = set(name1.lower().split('_'))
        words2 = set(name2.lower().split('_'))

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0.0


class KnowledgeQualityAnalyzer:
    """知识质量分析器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def analyze_completeness(self) -> Dict[str, Any]:
        """分析知识完整性"""
        total_entities = len(self.kg.entities)
        total_relations = len(self.kg.relations)

        entity_types = {}
        for entity in self.kg.entities.values():
            entity_types[entity.entity_type] = entity_types.get(entity.entity_type, 0) + 1

        return {
            'total_entities': total_entities,
            'total_relations': total_relations,
            'entity_types_distribution': entity_types,
            'avg_relations_per_entity': total_relations / total_entities if total_entities > 0 else 0,
            'completeness_score': self._calculate_completeness_score(total_entities, total_relations)
        }

    def _calculate_completeness_score(self, entities: int, relations: int) -> float:
        """计算完整性得分"""
        if entities == 0:
            return 0.0

        relation_density = relations / (entities * (entities - 1) / 2) if entities > 1 else 0
        return min(1.0, relation_density * 10)

    def analyze_confidence_distribution(self) -> Dict[str, Any]:
        """分析置信度分布"""
        confidences = [e.confidence for e in self.kg.entities.values()]

        if not confidences:
            return {'mean': 0, 'median': 0, 'low_confidence_count': 0}

        sorted_conf = sorted(confidences)
        median = sorted_conf[len(sorted_conf) // 2]

        return {
            'mean': sum(confidences) / len(confidences),
            'median': median,
            'min': min(confidences),
            'max': max(confidences),
            'low_confidence_count': len([c for c in confidences if c < 0.3]),
            'high_confidence_count': len([c for c in confidences if c >= 0.8])
        }

    def get_quality_report(self) -> Dict[str, Any]:
        """获取质量报告"""
        return {
            'timestamp': datetime.now().isoformat(),
            'completeness': self.analyze_completeness(),
            'confidence_distribution': self.analyze_confidence_distribution()
        }


class KnowledgePruner:
    """知识剪枝器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.prune_threshold = 0.25
        self.max_age_days = 180

    def should_prune_entity(self, entity: KnowledgeEntity) -> bool:
        """判断是否应该剪枝"""
        if entity.confidence < self.prune_threshold:
            return True

        age_days = (datetime.now() - entity.updated_at).days
        if age_days > self.max_age_days:
            related_count = len(self.kg.find_related_entities(entity.entity_id))
            if related_count == 0:
                return True

        return False

    def prune_isolated_entities(self) -> List[str]:
        """剪枝孤立实体"""
        pruned = []
        for entity_id, entity in list(self.kg.entities.items()):
            related = self.kg.find_related_entities(entity_id)
            if not related and entity.entity_type != EntityType.SERVICE:
                self.kg.delete_entity(entity_id)
                pruned.append(entity_id)
        return pruned

    def prune_low_confidence_entities(self) -> List[str]:
        """剪枝低置信度实体"""
        pruned = []
        for entity_id, entity in list(self.kg.entities.items()):
            if entity.confidence < self.prune_threshold:
                self.kg.delete_entity(entity_id)
                pruned.append(entity_id)
        return pruned


class KnowledgeManager:
    """知识管理器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.update_strategy = KnowledgeUpdateStrategy()
        self.knowledge_quality_analyzer = KnowledgeQualityAnalyzer(knowledge_graph)
        self.knowledge_pruner = KnowledgePruner(knowledge_graph)
        self.state_cache: Dict[str, Any] = {}

    def update_knowledge_from_perceptions(self, perceptions: List[Any]) -> Dict[str, Any]:
        """从感知数据更新知识"""
        updated_entities = 0
        new_entities = 0

        for perception in perceptions:
            entities = self._extract_entities_from_perception(perception)
            relations = self._extract_relations_from_perception(perception, entities)

            for entity in entities:
                existing_entity = self.knowledge_graph.get_entity(entity.entity_id)
                if existing_entity:
                    self._merge_entity_properties(existing_entity, entity)
                    existing_entity.confidence = max(existing_entity.confidence, entity.confidence)
                    existing_entity.updated_at = datetime.now()
                    updated_entities += 1
                else:
                    self.knowledge_graph.add_entity(entity)
                    new_entities += 1

            for relation in relations:
                existing_relation = self.knowledge_graph.relations.get(relation.relation_id)
                if existing_relation:
                    self._merge_relation_properties(existing_relation, relation)
                    existing_relation.confidence = max(existing_relation.confidence, relation.confidence)
                    existing_relation.strength = (existing_relation.strength + relation.strength) / 2
                    existing_relation.updated_at = datetime.now()
                else:
                    self.knowledge_graph.add_relation(relation)

        return {
            'updated_count': updated_entities,
            'new_count': new_entities,
            'total_entities': len(self.knowledge_graph.entities)
        }

    def _extract_entities_from_perception(self, perception: Any) -> List[KnowledgeEntity]:
        """从感知数据提取实体"""
        entities = []
        if hasattr(perception, 'perception_type'):
            entity_type = self._infer_entity_type(perception.perception_type)
            entity = KnowledgeEntity(
                entity_type=entity_type,
                name=f"{perception.perception_type}_{perception.perception_id[:8]}",
                properties={
                    'metrics': getattr(perception, 'metrics', {}),
                    'context': getattr(perception, 'context', {}),
                    'anomaly_detected': getattr(perception, 'anomaly_detected', False)
                },
                confidence=getattr(perception, 'confidence', 0.8),
                source='perception'
            )
            entities.append(entity)
        return entities

    def _extract_relations_from_perception(self, perception: Any, entities: List[KnowledgeEntity]) -> List[KnowledgeRelation]:
        """从感知数据提取关系"""
        relations = []
        for i, entity in enumerate(entities):
            if i > 0:
                relation = KnowledgeRelation(
                    relation_type=RelationType.RELATED_TO,
                    source_entity_id=entities[i - 1].entity_id,
                    target_entity_id=entity.entity_id,
                    properties={'extracted_from': 'perception'},
                    confidence=0.6
                )
                relations.append(relation)
        return relations

    def _infer_entity_type(self, perception_type: str) -> EntityType:
        """从感知类型推断实体类型"""
        type_mapping = {
            'performance': EntityType.METRIC,
            'resource': EntityType.METRIC,
            'behavior': EntityType.METRIC,
            'system_health': EntityType.SERVICE,
            'environment': EntityType.ENVIRONMENT,
            'error': EntityType.ROOT_CAUSE,
            'optimization': EntityType.LEARNING_PATTERN
        }
        return type_mapping.get(perception_type, EntityType.METRIC)

    def _merge_entity_properties(self, existing: KnowledgeEntity, new_entity: KnowledgeEntity):
        """合并实体属性"""
        for key, value in new_entity.properties.items():
            if key not in existing.properties:
                existing.properties[key] = value
            elif isinstance(value, dict) and isinstance(existing.properties[key], dict):
                existing.properties[key].update(value)

    def _merge_relation_properties(self, existing: KnowledgeRelation, new_relation: KnowledgeRelation):
        """合并关系属性"""
        for key, value in new_relation.properties.items():
            if key not in existing.properties:
                existing.properties[key] = value
            elif isinstance(value, (int, float)) and isinstance(existing.properties.get(key), (int, float)):
                existing.properties[key] = (existing.properties[key] + value) / 2

    def enhance_state_with_knowledge(self, state: Dict[str, Any], diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """用知识增强状态"""
        enhanced_state = state.copy()

        historical_success = self._get_historical_success_patterns(diagnosis)
        enhanced_state['historical_success_rate'] = historical_success.get('success_rate', 0.5)
        enhanced_state['similar_solution_count'] = historical_success.get('solution_count', 0)

        service_dependencies = self._get_service_dependency_info()
        enhanced_state['service_dependency_count'] = service_dependencies.get('dependency_count', 0)
        enhanced_state['critical_dependency_ratio'] = service_dependencies.get('critical_ratio', 0.0)

        knowledge_confidence = self._calculate_overall_knowledge_confidence()
        enhanced_state['knowledge_confidence'] = knowledge_confidence

        return enhanced_state

    def _get_historical_success_patterns(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """获取历史成功模式"""
        root_causes = diagnosis.get('root_causes', [])
        patterns = []

        for cause in root_causes:
            entities = self.knowledge_graph.get_entities_by_type(EntityType.LEARNING_PATTERN)
            for entity in entities:
                if cause.get('cause') in entity.name or entity.properties.get('root_causes'):
                    patterns.append({
                        'success': entity.properties.get('success', False),
                        'action': entity.properties.get('action_type')
                    })

        if patterns:
            success_count = len([p for p in patterns if p.get('success')])
            return {
                'success_rate': success_count / len(patterns),
                'solution_count': len(patterns)
            }

        return {'success_rate': 0.5, 'solution_count': 0}

    def _get_service_dependency_info(self) -> Dict[str, Any]:
        """获取服务依赖信息"""
        services = self.knowledge_graph.get_entities_by_type(EntityType.SERVICE)
        dependency_count = 0
        critical_count = 0

        for service in services:
            related = self.knowledge_graph.find_related_entities(service.entity_id)
            dependency_count += len(related)
            if service.properties.get('critical', False):
                critical_count += 1

        return {
            'dependency_count': dependency_count,
            'critical_ratio': critical_count / len(services) if services else 0.0
        }

    def _calculate_overall_knowledge_confidence(self) -> float:
        """计算整体知识置信度"""
        if not self.knowledge_graph.entities:
            return 0.0

        total_confidence = sum(e.confidence for e in self.knowledge_graph.entities.values())
        return total_confidence / len(self.knowledge_graph.entities)

    def validate_execution_plan(self, action: Dict[str, Any], diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """验证执行计划"""
        conflicts = self._check_knowledge_conflicts(action, diagnosis)

        if conflicts:
            return {
                'approved': False,
                'reason': f"Knowledge conflicts detected: {conflicts}",
                'conflicts': conflicts
            }

        historical_validation = self._validate_with_historical_data(action, diagnosis)

        if not historical_validation.get('approved', False):
            return {
                'approved': False,
                'reason': historical_validation.get('reason', 'Validation failed'),
                'historical_data': historical_validation.get('data')
            }

        risk_assessment = self._assess_execution_risk(action)

        if risk_assessment['risk_score'] > 0.8:
            return {
                'approved': False,
                'reason': f"High risk execution (score: {risk_assessment['risk_score']:.2f})",
                'risk_details': risk_assessment
            }

        return {
            'approved': True,
            'risk_score': risk_assessment['risk_score'],
            'historical_confidence': historical_validation.get('confidence', 0.0)
        }

    def _check_knowledge_conflicts(self, action: Dict[str, Any], diagnosis: Dict[str, Any]) -> List[str]:
        """检查知识冲突"""
        conflicts = []
        action_type = action.get('type', '')
        root_causes = diagnosis.get('root_causes', [])

        conflicting_patterns = self.knowledge_graph.get_entities_by_type(EntityType.LEARNING_PATTERN)
        for pattern in conflicting_patterns:
            if pattern.properties.get('action_type') == action_type:
                if not pattern.properties.get('success', True):
                    conflicts.append(f"Historical failure for action type: {action_type}")

        return conflicts

    def _validate_with_historical_data(self, action: Dict[str, Any], diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """基于历史数据验证"""
        root_causes = diagnosis.get('root_causes', [])

        if not root_causes:
            return {'approved': False, 'reason': 'No root causes available'}

        high_confidence_causes = [c for c in root_causes if c.get('confidence', 0) >= 0.7]

        if not high_confidence_causes:
            return {'approved': False, 'reason': 'Low confidence root causes'}

        validation_info = high_confidence_causes[0].get('knowledge_validation', {})
        historical_rate = validation_info.get('historical_success_rate', 0.5)

        return {
            'approved': historical_rate >= 0.5,
            'confidence': historical_rate,
            'data': {'root_cause': high_confidence_causes[0], 'success_rate': historical_rate}
        }

    def _assess_execution_risk(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """评估执行风险"""
        risk_factors = []

        action_type = action.get('type', '')
        if action_type in ['restart', 'scale']:
            risk_factors.append(0.3)

        if action.get('requires_downtime', False):
            risk_factors.append(0.4)

        affected_services = action.get('affected_services', [])
        if len(affected_services) > 3:
            risk_factors.append(0.2)

        base_risk = sum(risk_factors) / len(risk_factors) if risk_factors else 0.2

        return {
            'risk_score': min(1.0, base_risk),
            'risk_factors': risk_factors,
            'action_type': action_type
        }

    def preserve_evolution_knowledge(self, episode_id: str, evaluation: Dict[str, Any],
                                     action_config: Dict[str, Any], diagnosis: Dict[str, Any]):
        """沉淀进化知识"""
        optimization_entity = KnowledgeEntity(
            entity_type=EntityType.OPTIMIZATION,
            name=f"Optimization_{episode_id}",
            properties={
                'action_config': action_config,
                'success': evaluation.get('success', False),
                'reward': evaluation.get('reward', 0),
                'execution_time': datetime.now().isoformat(),
                'episode_id': episode_id
            },
            confidence=evaluation.get('scores', {}).get('overall', 0.5) if isinstance(evaluation.get('scores'), dict) else evaluation.get('reward', 0.5),
            source='evolution_engine'
        )
        self.knowledge_graph.add_entity(optimization_entity)

        for cause in diagnosis.get('root_causes', []):
            cause_entity = KnowledgeEntity(
                entity_type=EntityType.ROOT_CAUSE,
                name=cause.get('cause', f'cause_{episode_id}'),
                properties={
                    'confidence': cause.get('confidence', 0.5),
                    'evidence': cause.get('evidence', []),
                    'episode_id': episode_id
                },
                confidence=cause.get('confidence', 0.5),
                source='diagnosis'
            )
            self.knowledge_graph.add_entity(cause_entity)

            relation = KnowledgeRelation(
                relation_type=RelationType.SOLVED_BY,
                source_entity_id=cause.get('cause', f'cause_{episode_id}'),
                target_entity_id=optimization_entity.entity_id,
                properties={
                    'episode_id': episode_id,
                    'success': evaluation.get('success', False)
                },
                confidence=cause.get('confidence', 0.5)
            )
            self.knowledge_graph.add_relation(relation)

    def optimize_knowledge_graph(self) -> Dict[str, Any]:
        """优化知识图谱"""
        stats = {
            'pruned_entities': 0,
            'merged_entities': 0,
            'updated_entities': 0
        }

        entities_to_remove = []
        for entity_id, entity in self.knowledge_graph.entities.items():
            if entity.confidence < self.update_strategy.prune_confidence_threshold:
                entities_to_remove.append(entity_id)

        for entity_id in entities_to_remove:
            self.knowledge_graph.delete_entity(entity_id)
            stats['pruned_entities'] += 1

        service_entities = self.knowledge_graph.get_entities_by_type(EntityType.SERVICE)
        for service in service_entities:
            related = self.knowledge_graph.find_related_entities(service.entity_id, max_depth=1)
            if not related:
                service.properties['isolated'] = True
                stats['updated_entities'] += 1

        return stats

    def get_quality_report(self) -> Dict[str, Any]:
        """获取质量报告"""
        return self.knowledge_quality_analyzer.get_quality_report()
