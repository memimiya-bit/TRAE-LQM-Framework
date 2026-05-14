from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Any, Tuple, Callable
from enum import Enum
import uuid
from datetime import datetime, timedelta
import heapq

class EntityType(Enum):
    """实体类型"""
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
    KNOWLEDGE = "knowledge"
    THREAT = "threat"

class RelationType(Enum):
    """关系类型"""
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
    INJECTS = "injects"
    ANALYZES = "analyzes"
    TRIGGERS = "triggers"
    UPDATES = "updates"

class ConfidenceLevel(Enum):
    """置信度等级"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @staticmethod
    def from_score(score: float) -> 'ConfidenceLevel':
        if score >= 0.85:
            return ConfidenceLevel.HIGH
        elif score >= 0.60:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW

class InteractionMode(Enum):
    """知识服务交互模式"""
    DIRECT_QUERY = "direct_query"
    CACHED_ACCESS = "cached_access"
    BATCH_SYNCHRONIZATION = "batch_sync"

@dataclass
class KnowledgeEntity:
    """知识实体"""
    entity_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    entity_type: EntityType
    name: str
    properties: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    confidence: float = 1.0
    source: str = "system"
    timeliness: 'TimelinessMetrics' = field(default_factory=lambda: TimelinessMetrics())

    def is_fresh(self, max_age_seconds: int = 3600) -> bool:
        """检查知识是否新鲜"""
        age = (datetime.now() - self.updated_at).total_seconds()
        return age < max_age_seconds

    def get_confidence_level(self) -> ConfidenceLevel:
        """获取置信度等级"""
        return ConfidenceLevel.from_score(self.confidence)

@dataclass
class TimelinessMetrics:
    """时效性指标"""
    last_updated_timestamp: datetime = field(default_factory=datetime.now)
    decay_rate_coefficient: float = 0.01
    real_time_latency_ms: int = 100
    schema_version: str = "1.0.0"
    backward_compatibility: float = 1.0
    refresh_interval_seconds: int = 300

    def calculate_decay(self, age_seconds: float) -> float:
        """计算知识衰减率"""
        return max(0.0, 1.0 - (self.decay_rate_coefficient * age_seconds / 86400))

@dataclass
class KnowledgeRelation:
    """知识关系"""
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

    def get_confidence_level(self) -> ConfidenceLevel:
        """获取置信度等级"""
        return ConfidenceLevel.from_score(self.confidence)

@dataclass
class KnowledgeCache:
    """知识缓存"""
    cache_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    query: str = ""
    result: Any = None
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime = field(default_factory=lambda: datetime.now() + timedelta(minutes=5))
    hit_count: int = 0

    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at

class KnowledgeServiceInteraction:
    """知识服务交互模式管理器"""

    def __init__(self):
        self.mode_configs = {
            InteractionMode.DIRECT_QUERY: {"latency": "low", "consistency": "high", "cache_ttl": 0},
            InteractionMode.CACHED_ACCESS: {"latency": "medium", "consistency": "eventual", "cache_ttl": 300},
            InteractionMode.BATCH_SYNCHRONIZATION: {"latency": "high", "consistency": "high", "cache_ttl": 0}
        }

    def get_config(self, mode: InteractionMode) -> Dict[str, Any]:
        return self.mode_configs.get(mode, {})

    def select_optimal_mode(self, requirements: Dict[str, Any]) -> InteractionMode:
        """根据需求选择最优交互模式"""
        if requirements.get("low_latency"):
            return InteractionMode.DIRECT_QUERY
        elif requirements.get("high_throughput"):
            return InteractionMode.BATCH_SYNCHRONIZATION
        else:
            return InteractionMode.CACHED_ACCESS

class KnowledgeGraph:
    """知识图谱核心类 - 增强版"""

    def __init__(self):
        self.entities: Dict[str, KnowledgeEntity] = {}
        self.relations: Dict[str, KnowledgeRelation] = {}
        self.entity_indices: Dict[EntityType, Set[str]] = {et: set() for et in EntityType}
        self.relation_indices: Dict[RelationType, Set[str]] = {rt: set() for rt in RelationType}
        self.cache: Dict[str, KnowledgeCache] = {}
        self.interaction_manager = KnowledgeServiceInteraction()

    def add_entity(self, entity: KnowledgeEntity):
        """添加实体"""
        self.entities[entity.entity_id] = entity
        self.entity_indices[entity.entity_type].add(entity.entity_id)
        entity.updated_at = datetime.now()
        entity.timeliness.last_updated_timestamp = datetime.now()

    def add_relation(self, relation: KnowledgeRelation):
        """添加关系"""
        if relation.source_entity_id not in self.entities or relation.target_entity_id not in self.entities:
            raise ValueError("Source or target entity does not exist")
        self.relations[relation.relation_id] = relation
        self.relation_indices[relation.relation_type].add(relation.relation_id)
        relation.updated_at = datetime.now()

    def get_entity(self, entity_id: str) -> Optional[KnowledgeEntity]:
        """获取实体"""
        return self.entities.get(entity_id)

    def get_entities_by_type(self, entity_type: EntityType) -> List[KnowledgeEntity]:
        """按类型获取实体"""
        return [self.entities[entity_id] for entity_id in self.entity_indices[entity_type]]

    def get_entities_by_confidence(self, min_confidence: float) -> List[KnowledgeEntity]:
        """按置信度获取实体"""
        return [e for e in self.entities.values() if e.confidence >= min_confidence]

    def get_high_confidence_entities(self) -> List[KnowledgeEntity]:
        """获取高置信度实体（>=0.85）"""
        return self.get_entities_by_confidence(0.85)

    def get_medium_confidence_entities(self) -> List[KnowledgeEntity]:
        """获取中等置信度实体（0.60-0.85）"""
        return [e for e in self.entities.values() if 0.60 <= e.confidence < 0.85]

    def get_low_confidence_entities(self) -> List[KnowledgeEntity]:
        """获取低置信度实体（<0.60）"""
        return self.get_entities_by_confidence(0.60)

    def get_fresh_entities(self, max_age_seconds: int = 3600) -> List[KnowledgeEntity]:
        """获取新鲜实体"""
        return [e for e in self.entities.values() if e.is_fresh(max_age_seconds)]

    def get_relations_by_type(self, relation_type: RelationType) -> List[KnowledgeRelation]:
        """按类型获取关系"""
        return [self.relations[relation_id] for relation_id in self.relation_indices[relation_type]]

    def find_related_entities(self, entity_id: str, relation_type: Optional[RelationType] = None,
                            max_depth: int = 2) -> List[Tuple[KnowledgeEntity, KnowledgeRelation]]:
        """查找相关实体"""
        results = []
        visited = set([entity_id])
        current_level = [(entity_id, None)]

        for depth in range(max_depth):
            next_level = []
            for curr_id, via_relation in current_level:
                for rel in self.relations.values():
                    if rel.source_entity_id == curr_id and rel not in visited:
                        target = self.entities.get(rel.target_entity_id)
                        if target and (relation_type is None or rel.relation_type == relation_type):
                            results.append((target, rel))
                            next_level.append((rel.target_entity_id, rel))
                            visited.add(rel.relation_id)
            current_level = next_level
            if not current_level:
                break

        return results

    def query_with_confidence_filter(self, min_confidence: float,
                                    entity_types: Optional[List[EntityType]] = None) -> List[KnowledgeEntity]:
        """按置信度和类型查询实体"""
        entities = self.get_entities_by_confidence(min_confidence)
        if entity_types:
            entities = [e for e in entities if e.entity_type in entity_types]
        return entities

    def query_by_interaction_mode(self, query: str, mode: InteractionMode) -> Any:
        """根据交互模式查询"""
        cache_key = f"{mode.value}:{query}"

        if mode == InteractionMode.CACHED_ACCESS:
            cached = self.cache.get(cache_key)
            if cached and not cached.is_expired():
                cached.hit_count += 1
                return cached.result

        result = self._execute_query(query)
        self.cache[cache_key] = KnowledgeCache(
            query=query,
            result=result,
            expires_at=datetime.now() + timedelta(seconds=self.interaction_manager.get_config(mode)["cache_ttl"])
        )
        return result

    def _execute_query(self, query: str) -> Any:
        """执行查询"""
        return {"query": query, "entities_found": len(self.entities), "relations_found": len(self.relations)}

    def add_with_confidence(self, entity: KnowledgeEntity, source_confidence: float) -> KnowledgeEntity:
        """添加实体并计算置信度"""
        entity.confidence = source_confidence
        self.add_entity(entity)
        return entity

    def merge_similar_entities(self, entity_ids: List[str], merged_name: str) -> Optional[KnowledgeEntity]:
        """合并相似实体"""
        if not entity_ids:
            return None

        entities = [self.entities[eid] for eid in entity_ids if eid in self.entities]
        if not entities:
            return None

        base_entity = entities[0]
        avg_confidence = sum(e.confidence for e in entities) / len(entities)

        merged_properties = {}
        for entity in entities:
            merged_properties.update(entity.properties)

        merged = KnowledgeEntity(
            entity_type=base_entity.entity_type,
            name=merged_name,
            properties=merged_properties,
            confidence=avg_confidence,
            source="merged"
        )

        self.add_entity(merged)

        for entity_id in entity_ids:
            if entity_id in self.entities:
                del self.entities[entity_id]
                self.entity_indices[base_entity.entity_type].discard(entity_id)

        return merged

class KnowledgeConfidenceManager:
    """知识置信度管理器"""

    def __init__(self):
        self.confidence_thresholds = {
            ConfidenceLevel.HIGH: 0.85,
            ConfidenceLevel.MEDIUM: 0.60,
            ConfidenceLevel.LOW: 0.0
        }

    def calculate_entity_confidence(self, entity: KnowledgeEntity,
                                   source_reliability: float,
                                   data_completeness: float) -> float:
        """计算实体置信度"""
        return source_reliability * 0.6 + data_completeness * 0.4

    def classify_for_decision(self, entity: KnowledgeEntity) -> str:
        """分类决策用途"""
        level = entity.get_confidence_level()
        if level == ConfidenceLevel.HIGH:
            return "core_decision"
        elif level == ConfidenceLevel.MEDIUM:
            return "auxiliary_decision"
        else:
            return "human_review"

class ThreatKnowledgeInjector:
    """威胁情报注入器 - 知识驱动的安全机制"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def inject_threat_intelligence(self, threat_data: Dict[str, Any]):
        """注入威胁情报到知识图谱"""
        threat_entity = KnowledgeEntity(
            entity_type=EntityType.THREAT,
            name=threat_data.get("name", "unknown_threat"),
            properties=threat_data,
            confidence=threat_data.get("confidence", 0.8),
            source="threat_intelligence"
        )
        self.kg.add_entity(threat_entity)
        return threat_entity

    def analyze_threat_patterns(self) -> List[Dict[str, Any]]:
        """分析威胁模式"""
        threats = self.kg.get_entities_by_type(EntityType.THREAT)
        patterns = []
        for threat in threats:
            patterns.append({
                "threat_id": threat.entity_id,
                "name": threat.name,
                "confidence": threat.confidence,
                "properties": threat.properties
            })
        return patterns

class AdaptiveSecurityPolicy:
    """自适应安全策略"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def update_security_policy(self, threat_id: str, policy_update: Dict[str, Any]):
        """更新安全策略"""
        policy_entity = KnowledgeEntity(
            entity_type=EntityType.CONFIG,
            name=f"security_policy_{threat_id}",
            properties=policy_update,
            source="adaptive_security"
        )
        self.kg.add_entity(policy_entity)

    def get_defense_recommendations(self) -> List[str]:
        """获取防御建议"""
        threats = self.kg.get_entities_by_type(EntityType.THREAT)
        recommendations = []
        for threat in threats:
            if threat.get_confidence_level() == ConfidenceLevel.HIGH:
                recommendations.append(f"High priority: {threat.name}")
            elif threat.get_confidence_level() == ConfidenceLevel.MEDIUM:
                recommendations.append(f"Monitor: {threat.name}")
            else:
                recommendations.append(f"Review needed: {threat.name}")
        return recommendations

@dataclass
class KnowledgeSchemaVersion:
    """知识Schema版本管理"""
    version: str = "1.0.0"
    created_at: datetime = field(default_factory=datetime.now)
    entity_type_count: int = 0
    relation_type_count: int = 0
    total_entities: int = 0
    total_relations: int = 0
    changelog: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "entity_type_count": self.entity_type_count,
            "relation_type_count": self.relation_type_count,
            "total_entities": self.total_entities,
            "total_relations": self.total_relations,
            "changelog": self.changelog
        }

@dataclass
class EvolutionRecord:
    """知识演化记录"""
    record_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    evolution_type: str = ""
    entity_id: str = ""
    old_value: Any = None
    new_value: Any = None
    confidence_change: float = 0.0
    reason: str = ""

class KnowledgeVersionManager:
    """知识版本管理器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.current_version = KnowledgeSchemaVersion()
        self.version_history: List[KnowledgeSchemaVersion] = []
        self.evolution_records: List[EvolutionRecord] = []

    def create_snapshot(self) -> KnowledgeSchemaVersion:
        """创建知识图谱快照"""
        snapshot = KnowledgeSchemaVersion(
            version=self._generate_next_version(),
            created_at=datetime.now(),
            entity_type_count=len(EntityType),
            relation_type_count=len(RelationType),
            total_entities=len(self.kg.entities),
            total_relations=len(self.kg.relations),
            changelog=[]
        )
        self.version_history.append(snapshot)
        self.current_version = snapshot
        return snapshot

    def _generate_next_version(self) -> str:
        """生成下一个版本号"""
        parts = self.current_version.version.split(".")
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
        patch += 1
        return f"{major}.{minor}.{patch}"

    def record_evolution(self, evolution_type: str, entity_id: str,
                       old_value: Any, new_value: Any,
                       confidence_change: float, reason: str):
        """记录知识演化"""
        record = EvolutionRecord(
            evolution_type=evolution_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            confidence_change=confidence_change,
            reason=reason
        )
        self.evolution_records.append(record)

    def get_evolution_stats(self) -> Dict[str, Any]:
        """获取演化统计"""
        if not self.evolution_records:
            return {"total_evolutions": 0, "by_type": {}}

        by_type = {}
        for record in self.evolution_records:
            if record.evolution_type not in by_type:
                by_type[record.evolution_type] = {"count": 0, "avg_confidence_change": 0}
            by_type[record.evolution_type]["count"] += 1
            by_type[record.evolution_type]["avg_confidence_change"] += record.confidence_change

        for et in by_type:
            count = by_type[et]["count"]
            by_type[et]["avg_confidence_change"] /= count

        return {
            "total_evolutions": len(self.evolution_records),
            "by_type": by_type,
            "version_history_length": len(self.version_history)
        }

    def get_backward_compatible(self, target_version: str) -> bool:
        """检查版本兼容性"""
        current_parts = [int(x) for x in self.current_version.version.split(".")]
        target_parts = [int(x) for x in target_version.split(".")]

        if current_parts[0] != target_parts[0]:
            return False
        if current_parts[1] > target_parts[1]:
            return True
        return current_parts[1] == target_parts[1] and current_parts[2] >= target_parts[2]

class KnowledgeEvolutionTracker:
    """知识演化追踪器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.version_manager = KnowledgeVersionManager(knowledge_graph)
        self.entity_lifecycle: Dict[str, Dict[str, Any]] = {}

    def track_entity_creation(self, entity: KnowledgeEntity):
        """追踪实体创建"""
        self.entity_lifecycle[entity.entity_id] = {
            "created_at": datetime.now(),
            "updated_count": 0,
            "confidence_history": [entity.confidence],
            "status": "active"
        }

    def track_entity_update(self, entity_id: str, old_confidence: float, new_confidence: float):
        """追踪实体更新"""
        if entity_id in self.entity_lifecycle:
            lifecycle = self.entity_lifecycle[entity_id]
            lifecycle["updated_count"] += 1
            lifecycle["confidence_history"].append(new_confidence)
            lifecycle["last_updated"] = datetime.now()

            self.version_manager.record_evolution(
                evolution_type="update",
                entity_id=entity_id,
                old_value=old_confidence,
                new_value=new_confidence,
                confidence_change=new_confidence - old_confidence,
                reason="Confidence updated"
            )

    def track_entity_deletion(self, entity_id: str):
        """追踪实体删除"""
        if entity_id in self.entity_lifecycle:
            self.entity_lifecycle[entity_id]["status"] = "deleted"
            self.entity_lifecycle[entity_id]["deleted_at"] = datetime.now()

    def get_entity_lifecycle(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """获取实体生命周期"""
        return self.entity_lifecycle.get(entity_id)

    def get_quality_metrics(self) -> Dict[str, Any]:
        """获取知识质量指标"""
        total_entities = len(self.kg.entities)
        if total_entities == 0:
            return {"quality_score": 0, "coverage": 0, "freshness": 0}

        high_conf = len(self.kg.get_high_confidence_entities())
        medium_conf = len(self.kg.get_medium_confidence_entities())
        low_conf = len(self.kg.get_low_confidence_entities())

        fresh_entities = len(self.kg.get_fresh_entities())

        quality_score = (high_conf * 1.0 + medium_conf * 0.6 + low_conf * 0.3) / total_entities
        coverage = (high_conf + medium_conf) / total_entities
        freshness = fresh_entities / total_entities if total_entities > 0 else 0

        return {
            "quality_score": round(quality_score, 3),
            "coverage": round(coverage, 3),
            "freshness": round(freshness, 3),
            "confidence_distribution": {
                "high": high_conf,
                "medium": medium_conf,
                "low": low_conf
            },
            "total_entities": total_entities,
            "total_relations": len(self.kg.relations)
        }
