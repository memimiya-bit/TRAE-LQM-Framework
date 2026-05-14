from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid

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

    def add_entity(self, entity: KnowledgeEntity):
        self.entities[entity.entity_id] = entity

    def get_entity(self, entity_id: str) -> Optional[KnowledgeEntity]:
        return self.entities.get(entity_id)

    def get_entities_by_type(self, entity_type: EntityType) -> List[KnowledgeEntity]:
        return [e for e in self.entities.values() if e.entity_type == entity_type]

    def get_relations_by_type(self, relation_type: RelationType) -> List[KnowledgeRelation]:
        return [r for r in self.relations.values() if r.relation_type == relation_type]

    def get_statistics(self) -> Dict[str, int]:
        return {
            'total_entities': len(self.entities),
            'total_relations': len(self.relations)
        }

class KnowledgeEnhancer:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph

    def enhance_analysis(self, base_result: Dict[str, Any], perceptions: List[PerceptionData]) -> Dict[str, Any]:
        enhanced = base_result.copy()
        enhanced['knowledge_enhanced'] = True
        enhanced['perception_count'] = len(perceptions)

        if 'root_causes' in enhanced:
            for cause in enhanced['root_causes']:
                cause_entity = self._find_or_create_cause_entity(cause)
                if cause_entity:
                    cause['entity_id'] = cause_entity.entity_id
                    cause['knowledge_confidence'] = cause_entity.confidence

        return enhanced

    def _find_or_create_cause_entity(self, cause: Dict[str, Any]) -> Optional[KnowledgeEntity]:
        cause_name = cause.get('cause', '')

        for entity in self.knowledge_graph.get_entities_by_type(EntityType.ROOT_CAUSE):
            if entity.name.lower() == cause_name.lower():
                return entity

        new_entity = KnowledgeEntity(
            entity_type=EntityType.ROOT_CAUSE,
            name=cause_name,
            properties={
                'confidence': cause.get('confidence', 0.5),
                'first_observed': datetime.now().isoformat()
            },
            confidence=cause.get('confidence', 0.5),
            source='root_cause_analyzer'
        )
        self.knowledge_graph.add_entity(new_entity)
        return new_entity

class RootCauseAnalyzer:
    def analyze_root_cause(self, perceptions: List[PerceptionData]) -> Dict[str, Any]:
        root_causes = []

        for perception in perceptions:
            if perception.anomaly_detected:
                cause = self._identify_cause_from_perception(perception)
                if cause:
                    root_causes.append(cause)

        return {
            'root_causes': root_causes,
            'analysis_timestamp': datetime.now().isoformat(),
            'perceptions_analyzed': len(perceptions)
        }

    def _identify_cause_from_perception(self, perception: PerceptionData) -> Optional[Dict[str, Any]]:
        metrics = perception.metrics

        if 'latency' in metrics or 'error_rate' in metrics:
            return {
                'cause': 'performance_degradation',
                'confidence': 0.8,
                'evidence': metrics,
                'perception_id': perception.perception_id
            }

        if 'cpu_usage' in metrics or 'memory_usage' in metrics:
            return {
                'cause': 'resource_bottleneck',
                'confidence': 0.85,
                'evidence': metrics,
                'perception_id': perception.perception_id
            }

        return None

class KnowledgeDrivenRootCauseAnalyzer(RootCauseAnalyzer):
    def __init__(self, knowledge_graph: KnowledgeGraph):
        super().__init__()
        self.knowledge_graph = knowledge_graph
        self.knowledge_enhancer = KnowledgeEnhancer(knowledge_graph)

    def analyze_root_cause(self, perceptions: List[PerceptionData]) -> Dict[str, Any]:
        base_result = super().analyze_root_cause(perceptions)

        knowledge_enhanced_result = self.knowledge_enhancer.enhance_analysis(base_result, perceptions)

        validated_result = self._validate_with_knowledge(knowledge_enhanced_result)

        knowledge_recommendations = self._generate_knowledge_recommendations(validated_result)
        if 'recommendations' not in validated_result:
            validated_result['recommendations'] = []
        validated_result['recommendations'].extend(knowledge_recommendations)

        return validated_result

    def _validate_with_knowledge(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        validated_causes = []

        for cause in analysis_result.get('root_causes', []):
            cause_name = cause['cause']

            similar_causes = self._find_similar_causes_in_knowledge(cause_name, cause['confidence'])

            if similar_causes:
                validation_score = self._calculate_validation_score(similar_causes, cause)

                validated_confidence = min(1.0, cause['confidence'] * (0.6 + 0.4 * validation_score))

                validated_cause = {
                    **cause,
                    'confidence': validated_confidence,
                    'knowledge_validation': {
                        'similar_causes_found': len(similar_causes),
                        'validation_score': validation_score,
                        'historical_success_rate': self._calculate_historical_success_rate(similar_causes)
                    }
                }

                validated_causes.append(validated_cause)
            else:
                cause['knowledge_validation'] = {
                    'status': 'new_discovery',
                    'requires_verification': True
                }
                validated_causes.append(cause)

        analysis_result['root_causes'] = validated_causes
        analysis_result['knowledge_enriched'] = True

        return analysis_result

    def _find_similar_causes_in_knowledge(self, cause_name: str, min_confidence: float = 0.7) -> List[Dict[str, Any]]:
        similar_causes = []

        root_cause_entities = self.knowledge_graph.get_entities_by_type(EntityType.ROOT_CAUSE)

        for entity in root_cause_entities:
            similarity = self._calculate_cause_similarity(cause_name, entity.name)

            if similarity > 0.7 and entity.confidence >= min_confidence:
                similar_causes.append({
                    'entity': entity,
                    'similarity': similarity,
                    'historical_data': entity.properties.get('historical_solutions', []),
                    'success_rate': entity.properties.get('success_rate', 0.0)
                })

        similar_causes.sort(key=lambda x: x['similarity'] * x['entity'].confidence, reverse=True)

        return similar_causes[:5]

    def _calculate_cause_similarity(self, cause1: str, cause2: str) -> float:
        words1 = set(cause1.lower().split('_'))
        words2 = set(cause2.lower().split('_'))

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0.0

    def _calculate_validation_score(self, similar_causes: List[Dict[str, Any]], current_cause: Dict[str, Any]) -> float:
        total_weight = 0.0
        weighted_score = 0.0

        for similar_cause in similar_causes:
            entity = similar_cause['entity']
            similarity = similar_cause['similarity']
            confidence = entity.confidence

            success_rate = similar_cause['success_rate']

            weight = similarity * confidence
            total_weight += weight

            score = success_rate if success_rate > 0 else 0.7

            weighted_score += score * weight

        return weighted_score / total_weight if total_weight > 0 else 0.5

    def _calculate_historical_success_rate(self, similar_causes: List[Dict[str, Any]]) -> float:
        success_rates = [cause['success_rate'] for cause in similar_causes if cause['success_rate'] > 0]

        if not success_rates:
            return 0.0

        return sum(success_rates) / len(success_rates)

    def _generate_knowledge_recommendations(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        knowledge_recommendations = []

        for cause in analysis_result.get('root_causes', []):
            validation_info = cause.get('knowledge_validation', {})

            if validation_info.get('status') == 'new_discovery':
                knowledge_recommendations.append({
                    'type': 'verification_required',
                    'cause': cause['cause'],
                    'message': f"新发现的根因 '{cause['cause']}' 需要验证",
                    'priority': 'high'
                })
            else:
                historical_rate = validation_info.get('historical_success_rate', 0)
                if historical_rate > 0.7:
                    knowledge_recommendations.append({
                        'type': 'historical_success',
                        'cause': cause['cause'],
                        'message': f"基于历史数据，'{cause['cause']}' 的解决方案成功率为 {historical_rate:.0%}",
                        'priority': 'medium',
                        'success_rate': historical_rate
                    })

                similar_count = validation_info.get('similar_causes_found', 0)
                if similar_count > 0:
                    knowledge_recommendations.append({
                        'type': 'similar_cases',
                        'cause': cause['cause'],
                        'message': f"发现 {similar_count} 个相似的历史根因案例",
                        'priority': 'low',
                        'similar_cases': similar_count
                    })

        return knowledge_recommendations

class DiagnosisGraph:
    def __init__(self):
        self.symptoms: Dict[str, str] = {}
        self.causes: Dict[str, str] = {}
        self.solutions: Dict[str, List[str]] = {}
        self.symptom_cause_links: Dict[str, List[str]] = {}

    def add_diagnosis(self, symptom: str, cause: str, solution: str):
        if symptom not in self.symptom_cause_links:
            self.symptom_cause_links[symptom] = []
        if cause not in self.symptom_cause_links[symptom]:
            self.symptom_cause_links[symptom].append(cause)

        if cause not in self.solutions:
            self.solutions[cause] = []
        if solution not in self.solutions[cause]:
            self.solutions[cause].append(solution)

        self.symptoms[symptom] = cause
        self.causes[cause] = solution

    def find_root_cause(self, symptom: str) -> List[str]:
        path = [symptom]
        current = symptom
        visited = set([symptom])

        while current in self.symptoms:
            current = self.symptoms[current]
            if current in visited:
                break
            visited.add(current)
            path.append(current)

        return path

    def get_solution(self, cause: str) -> Optional[List[str]]:
        return self.solutions.get(cause)

    def get_all_symptoms(self) -> List[str]:
        return list(self.symptoms.keys())

    def get_all_causes(self) -> List[str]:
        return list(self.causes.keys())

class AutoDiagnoser:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.diagnosis_graph = DiagnosisGraph()
        self.root_cause_analyzer = KnowledgeDrivenRootCauseAnalyzer(knowledge_graph)
        self._build_diagnosis_graph()

    def _build_diagnosis_graph(self):
        anomalies = self.kg.get_entities_by_type(EntityType.ANOMALY)
        root_causes = self.kg.get_entities_by_type(EntityType.ROOT_CAUSE)
        optimizations = self.kg.get_entities_by_type(EntityType.OPTIMIZATION)

        for anomaly in anomalies:
            for cause in root_causes:
                self.diagnosis_graph.add_diagnosis(
                    symptom=anomaly.name,
                    cause=cause.name,
                    solution=""
                )

        for cause in root_causes:
            for solution in optimizations:
                self.diagnosis_graph.add_diagnosis(
                    symptom="",
                    cause=cause.name,
                    solution=solution.name
                )

    def diagnose(self, problem: str) -> Dict[str, Any]:
        root_cause_path = self.diagnosis_graph.find_root_cause(problem)

        if len(root_cause_path) > 1:
            root_cause = root_cause_path[-1]
            solutions = self.diagnosis_graph.get_solution(root_cause) or []
        else:
            root_cause = problem
            solutions = []

        return {
            'problem': problem,
            'root_cause_path': root_cause_path,
            'root_cause': root_cause,
            'solutions': solutions,
            'confidence': self._calculate_confidence(root_cause_path)
        }

    def diagnose_with_knowledge(self, perceptions: List[PerceptionData]) -> Dict[str, Any]:
        return self.root_cause_analyzer.analyze_root_cause(perceptions)

    def _calculate_confidence(self, path: List[str]) -> float:
        if len(path) <= 1:
            return 0.3
        base_confidence = 0.7
        length_bonus = min(len(path) * 0.05, 0.25)
        return min(1.0, base_confidence + length_bonus)

    def suggest_optimizations(self, service_name: str) -> List[Dict[str, Any]]:
        optimizations = []
        services = self.kg.get_entities_by_type(EntityType.SERVICE)

        for service in services:
            if service.name == service_name:
                for opt in self.kg.get_entities_by_type(EntityType.OPTIMIZATION):
                    optimizations.append({
                        'optimization_name': opt.name,
                        'description': opt.properties.get('description', ''),
                        'impact': opt.confidence,
                        'confidence': opt.confidence
                    })

        return sorted(optimizations, key=lambda x: x['impact'], reverse=True)

    def add_new_diagnosis(self, symptom: str, cause: str, solution: str):
        self.diagnosis_graph.add_diagnosis(symptom, cause, solution)

        symptom_entity = KnowledgeEntity(
            entity_type=EntityType.ANOMALY,
            name=symptom,
            properties={'type': 'symptom'}
        )
        self.kg.add_entity(symptom_entity)

        cause_entity = KnowledgeEntity(
            entity_type=EntityType.ROOT_CAUSE,
            name=cause,
            properties={'type': 'cause', 'success_rate': 0.0}
        )
        self.kg.add_entity(cause_entity)

        solution_entity = KnowledgeEntity(
            entity_type=EntityType.OPTIMIZATION,
            name=solution,
            properties={'type': 'solution'}
        )
        self.kg.add_entity(solution_entity)
