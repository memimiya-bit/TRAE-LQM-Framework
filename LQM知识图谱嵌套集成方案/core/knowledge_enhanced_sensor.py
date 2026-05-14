from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Any, Tuple
from enum import Enum
import uuid
from datetime import datetime

class EntityType(Enum):
    SERVICE = "service"
    CONFIG = "config"
    METRIC = "metric"
    ANOMALY = "anomaly"
    ROOT_CAUSE = "root_cause"
    OPTIMIZATION = "optimization"
    LEARNING_PATTERN = "learning_pattern"
    DEPENDENCY = "dependency"
    USER = "user"
    ENVIRONMENT = "environment"

class RelationType(Enum):
    DEPENDS_ON = "depends_on"
    CALLS = "calls"
    CONFIGURED_BY = "configured_by"
    AFFECTS = "affects"
    CAUSES = "causes"
    SOLVED_BY = "solved_by"
    LEARNED_FROM = "learned_from"
    SIMILAR_TO = "similar_to"
    CONTAINS = "contains"
    BELONGS_TO = "belongs_to"

class PerceptionType(Enum):
    PERFORMANCE = "performance"
    RESOURCE = "resource"
    BEHAVIOR = "behavior"
    ENVIRONMENT = "environment"
    USER_INTERACTION = "user_interaction"
    SYSTEM_HEALTH = "system_health"

@dataclass
class KnowledgeEntity:
    entity_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    entity_type: EntityType
    name: str
    properties: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    confidence: float = 1.0
    source: str = "system"

@dataclass
class KnowledgeRelation:
    relation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    relation_type: RelationType
    source_entity_id: str
    target_entity_id: str
    properties: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    confidence: float = 1.0
    strength: float = 1.0

@dataclass
class PerceptionData:
    perception_id: str
    perception_type: PerceptionType
    timestamp: datetime
    source: str
    metrics: Dict[str, Any]
    context: Dict[str, Any]
    confidence: float
    anomaly_detected: bool = False

class KnowledgeGraph:
    def __init__(self):
        self.entities: Dict[str, KnowledgeEntity] = {}
        self.relations: Dict[str, KnowledgeRelation] = {}
        self.entity_indices: Dict[EntityType, Set[str]] = {et: set() for et in EntityType}
        self.relation_indices: Dict[RelationType, Set[str]] = {rt: set() for rt in RelationType}

    def add_entity(self, entity: KnowledgeEntity):
        self.entities[entity.entity_id] = entity
        self.entity_indices[entity.entity_type].add(entity.entity_id)
        entity.updated_at = datetime.now()

    def add_relation(self, relation: KnowledgeRelation):
        if relation.source_entity_id not in self.entities or relation.target_entity_id not in self.entities:
            raise ValueError("Source or target entity does not exist")
        self.relations[relation.relation_id] = relation
        self.relation_indices[relation.relation_type].add(relation.relation_id)
        relation.updated_at = datetime.now()

    def get_entity(self, entity_id: str) -> Optional[KnowledgeEntity]:
        return self.entities.get(entity_id)

    def get_entities_by_type(self, entity_type: EntityType) -> List[KnowledgeEntity]:
        return [self.entities[entity_id] for entity_id in self.entity_indices[entity_type]]

    def find_related_entities(self, entity_id: str, relation_type: Optional[RelationType] = None,
                            max_depth: int = 2) -> List[Tuple[KnowledgeEntity, KnowledgeRelation]]:
        results = []
        visited = set([entity_id])
        current_level = [(entity_id, None)]

        for depth in range(max_depth):
            next_level = []
            for current_entity_id, incoming_relation in current_level:
                for relation_id in self.relations:
                    relation = self.relations[relation_id]
                    if relation.source_entity_id == current_entity_id:
                        if relation_type is None or relation.relation_type == relation_type:
                            target_entity = self.get_entity(relation.target_entity_id)
                            if target_entity and relation.target_entity_id not in visited:
                                results.append((target_entity, relation))
                                visited.add(relation.target_entity_id)
                                next_level.append((relation.target_entity_id, relation))
            current_level = next_level
        return results

    def get_statistics(self) -> Dict[str, int]:
        return {
            'total_entities': len(self.entities),
            'total_relations': len(self.relations)
        }

class SemanticAnalyzer:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.embedding_cache: Dict[str, List[float]] = {}

    def extract_entities(self, metrics: Dict[str, Any], context: Dict[str, Any]) -> List[KnowledgeEntity]:
        entities = []

        service_name = context.get('service_name')
        if service_name:
            service_entity = KnowledgeEntity(
                entity_type=EntityType.SERVICE,
                name=service_name,
                properties={
                    'service_type': context.get('service_type', 'microservice'),
                    'environment': context.get('environment', 'production')
                },
                confidence=0.95,
                source='semantic_analyzer'
            )
            entities.append(service_entity)

        for metric_name, metric_value in metrics.items():
            if 'config' in metric_name.lower() or 'setting' in metric_name.lower():
                config_entity = KnowledgeEntity(
                    entity_type=EntityType.CONFIG,
                    name=f"config_{metric_name}",
                    properties={'value': metric_value, 'source': 'sensor'},
                    confidence=0.85,
                    source='semantic_analyzer'
                )
                entities.append(config_entity)

            if isinstance(metric_value, (int, float)):
                if 'latency' in metric_name.lower() or 'time' in metric_name.lower():
                    metric_entity = KnowledgeEntity(
                        entity_type=EntityType.METRIC,
                        name=f"metric_{metric_name}",
                        properties={'value': metric_value, 'unit': 'ms'},
                        confidence=0.90,
                        source='semantic_analyzer'
                    )
                    entities.append(metric_entity)

                if 'error' in metric_name.lower() or 'fail' in metric_name.lower():
                    anomaly_entity = KnowledgeEntity(
                        entity_type=EntityType.ANOMALY,
                        name=f"anomaly_{metric_name}",
                        properties={'value': metric_value, 'severity': 'high' if metric_value > 0.05 else 'low'},
                        confidence=0.80,
                        source='semantic_analyzer'
                    )
                    entities.append(anomaly_entity)

        return entities

    def discover_relations(self, entities: List[KnowledgeEntity]) -> List[KnowledgeRelation]:
        relations = []

        services = [e for e in entities if e.entity_type == EntityType.SERVICE]
        metrics = [e for e in entities if e.entity_type == EntityType.METRIC]
        anomalies = [e for e in entities if e.entity_type == EntityType.ANOMALY]

        for service in services:
            for metric in metrics:
                if RelationType.AFFECTS.value in [r.relation_type.value for r in relations]:
                    continue
                relation = KnowledgeRelation(
                    relation_type=RelationType.AFFECTS,
                    source_entity_id=service.entity_id,
                    target_entity_id=metric.entity_id,
                    properties={'direction': 'positive'},
                    confidence=0.75,
                    strength=0.80
                )
                relations.append(relation)

        for metric in metrics:
            for anomaly in anomalies:
                relation = KnowledgeRelation(
                    relation_type=RelationType.CAUSES,
                    source_entity_id=metric.entity_id,
                    target_entity_id=anomaly.entity_id,
                    properties={'type': 'metric_anomaly'},
                    confidence=0.70,
                    strength=0.75
                )
                relations.append(relation)

        return relations

    def calculate_similarity(self, perception: PerceptionData) -> float:
        return 0.85

    def calculate_knowledge_confidence(self, entities: List[KnowledgeEntity]) -> float:
        if not entities:
            return 0.0
        total_confidence = sum(e.confidence for e in entities)
        return min(1.0, total_confidence / len(entities) * 1.2)

class KnowledgeEnhancedSensor:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.semantic_analyzer = SemanticAnalyzer(knowledge_graph)
        self.perception_history: List[PerceptionData] = []
        self.anomaly_thresholds = {
            'performance': {'latency_p95': 200, 'error_rate': 0.01},
            'resource': {'cpu_usage': 0.85, 'memory_usage': 0.90}
        }

    async def collect_perceptions(self) -> List[PerceptionData]:
        base_perceptions = await self._collect_base_perceptions()
        enhanced_perceptions = []

        for perception in base_perceptions:
            entities = self.semantic_analyzer.extract_entities(perception.metrics, perception.context)
            relations = self.semantic_analyzer.discover_relations(entities)

            enhanced_context = perception.context.copy()
            enhanced_context['knowledge_entities'] = [e.entity_id for e in entities]
            enhanced_context['knowledge_relations'] = [r.relation_id for r in relations]
            enhanced_context['semantic_similarity'] = self.semantic_analyzer.calculate_similarity(perception)

            knowledge_confidence = self.semantic_analyzer.calculate_knowledge_confidence(entities)
            enhanced_confidence = max(perception.confidence, knowledge_confidence)

            enhanced_perception = PerceptionData(
                perception_id=f"kg_{perception.perception_id}",
                perception_type=perception.perception_type,
                timestamp=perception.timestamp,
                source=f"{perception.source}_knowledge_enhanced",
                metrics=perception.metrics.copy(),
                context=enhanced_context,
                confidence=enhanced_confidence,
                anomaly_detected=perception.anomaly_detected
            )
            enhanced_perceptions.append(enhanced_perception)

            self._update_knowledge_graph(entities, relations, perception)

        return enhanced_perceptions + base_perceptions

    async def _collect_base_perceptions(self) -> List[PerceptionData]:
        return [
            PerceptionData(
                perception_id="perf_001",
                perception_type=PerceptionType.PERFORMANCE,
                timestamp=datetime.now(),
                source="performance_monitor",
                metrics={'latency_p95': 150, 'error_rate': 0.005, 'throughput': 1200},
                context={'service_name': 'lqm_core', 'service_type': 'core'},
                confidence=0.95,
                anomaly_detected=False
            ),
            PerceptionData(
                perception_id="res_001",
                perception_type=PerceptionType.RESOURCE,
                timestamp=datetime.now(),
                source="system_monitor",
                metrics={'cpu_usage': 0.65, 'memory_usage': 0.70},
                context={'host': 'localhost'},
                confidence=0.98,
                anomaly_detected=False
            )
        ]

    def _update_knowledge_graph(self, entities: List[KnowledgeEntity],
                              relations: List[KnowledgeRelation],
                              perception: PerceptionData):
        for entity in entities:
            existing_entity = self.knowledge_graph.get_entity(entity.entity_id)
            if existing_entity:
                existing_entity.properties.update(entity.properties)
                existing_entity.confidence = max(existing_entity.confidence, entity.confidence)
                existing_entity.updated_at = datetime.now()
            else:
                self.knowledge_graph.add_entity(entity)

        for relation in relations:
            existing_relation = self.knowledge_graph.relations.get(relation.relation_id)
            if existing_relation:
                existing_relation.properties.update(relation.properties)
                existing_relation.confidence = max(existing_relation.confidence, relation.confidence)
                existing_relation.strength = (existing_relation.strength + relation.strength) / 2
                existing_relation.updated_at = datetime.now()
            else:
                try:
                    self.knowledge_graph.add_relation(relation)
                except ValueError:
                    pass

        perception_entity = KnowledgeEntity(
            entity_type=EntityType.METRIC,
            name=f"Perception_{perception.perception_id}",
            properties={
                'timestamp': perception.timestamp.isoformat(),
                'perception_type': perception.perception_type.value,
                'anomaly_detected': perception.anomaly_detected,
                'confidence': perception.confidence
            },
            source='sensor'
        )
        self.knowledge_graph.add_entity(perception_entity)

        for entity in entities:
            try:
                relation = KnowledgeRelation(
                    relation_type=RelationType.CONTAINS,
                    source_entity_id=perception_entity.entity_id,
                    target_entity_id=entity.entity_id,
                    properties={'context': perception.context},
                    confidence=perception.confidence
                )
                self.knowledge_graph.add_relation(relation)
            except ValueError:
                pass

    def get_perception_statistics(self) -> Dict[str, Any]:
        total = len(self.perception_history)
        anomalies = sum(1 for p in self.perception_history if p.anomaly_detected)
        avg_confidence = sum(p.confidence for p in self.perception_history) / total if total > 0 else 0

        return {
            'total_perceptions': total,
            'anomaly_count': anomalies,
            'anomaly_rate': anomalies / total if total > 0 else 0,
            'average_confidence': avg_confidence,
            'kg_entities': self.knowledge_graph.get_statistics()['total_entities'],
            'kg_relations': self.knowledge_graph.get_statistics()['total_relations']
        }
