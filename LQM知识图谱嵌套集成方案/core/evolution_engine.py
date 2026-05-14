from typing import Dict, Any, List, Optional
from datetime import datetime
from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType

class ExperienceLearner:
    def refine(self, experience: Dict[str, Any]) -> Dict[str, Any]:
        refined = {
            'skill': experience.get('skill', ''),
            'context': experience.get('context', {}),
            'outcome': experience.get('outcome', {}),
            'confidence': self._calculate_confidence(experience),
            'timestamp': datetime.now()
        }
        return refined

    def _calculate_confidence(self, experience: Dict[str, Any]) -> float:
        outcome = experience.get('outcome', {})
        if outcome.get('success', False):
            return min(1.0, outcome.get('performance_score', 0.8) * 0.9 + 0.1)
        return 0.3

class KnowledgeValidator:
    def validate(self, experience: Dict[str, Any]) -> bool:
        required_fields = ['skill', 'context', 'outcome']
        for field in required_fields:
            if field not in experience:
                return False
        return True

    def validate_knowledge(self, knowledge: Dict[str, Any]) -> bool:
        if not isinstance(knowledge, dict):
            return False
        return 'patterns' in knowledge or 'entities' in knowledge

class PatternOptimizer:
    def optimize(self, patterns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return sorted(patterns, key=lambda p: p.get('confidence', 0), reverse=True)[:10]

class SelfEvolutionEngine:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.learner = ExperienceLearner()
        self.validator = KnowledgeValidator()
        self.optimizer = PatternOptimizer()
        self.experiences = []
        self.patterns = []

    def evolve(self, new_experience: Dict[str, Any]) -> Dict[str, Any]:
        validated = self.validator.validate(new_experience)
        if not validated:
            return {"status": "rejected", "reason": "Invalid experience format"}

        refined = self.learner.refine(new_experience)
        self.experiences.append(refined)

        self._integrate_experience(refined)
        new_knowledge = self._discover_patterns()

        if new_knowledge and self.validator.validate_knowledge(new_knowledge):
            self._solidify_knowledge(new_knowledge)

        return {
            "status": "evolved",
            "new_patterns": new_knowledge,
            "total_experiences": len(self.experiences)
        }

    def _integrate_experience(self, experience: Dict[str, Any]):
        skill_name = experience.get('skill', '')
        context = experience.get('context', {})

        skill_entity = KnowledgeEntity(
            entity_type=EntityType.LEARNING_PATTERN,
            name=skill_name,
            properties=context,
            confidence=experience.get('confidence', 0.8),
            source="evolution"
        )
        self.kg.add_entity(skill_entity)

        if 'related_service' in context:
            service_entities = self.kg.get_entities_by_type(EntityType.SERVICE)
            for service in service_entities:
                if service.name == context['related_service']:
                    relation = KnowledgeRelation(
                        relation_type=RelationType.LEARNED_FROM,
                        source_entity_id=skill_entity.entity_id,
                        target_entity_id=service.entity_id,
                        confidence=experience.get('confidence', 0.8),
                        strength=0.7
                    )
                    self.kg.add_relation(relation)
                    break

    def _discover_patterns(self) -> Optional[Dict[str, Any]]:
        if len(self.experiences) < 3:
            return None

        patterns = []
        recent_experiences = self.experiences[-10:]

        for exp in recent_experiences:
            patterns.append({
                'pattern_id': f"pattern_{datetime.now().timestamp()}",
                'skill': exp.get('skill'),
                'context_signature': hash(str(exp.get('context', {}))),
                'confidence': exp.get('confidence', 0.5),
                'frequency': sum(1 for e in recent_experiences if e.get('skill') == exp.get('skill'))
            })

        optimized_patterns = self.optimizer.optimize(patterns)
        self.patterns.extend(optimized_patterns)

        return {
            'patterns': optimized_patterns,
            'discovered_at': datetime.now().isoformat()
        }

    def _solidify_knowledge(self, knowledge: Dict[str, Any]):
        for pattern in knowledge.get('patterns', []):
            pattern_entity = KnowledgeEntity(
                entity_type=EntityType.LEARNING_PATTERN,
                name=f"Pattern_{pattern.get('skill')}",
                properties={
                    'frequency': pattern.get('frequency'),
                    'confidence': pattern.get('confidence')
                },
                confidence=pattern.get('confidence', 0.5),
                source="evolution"
            )
            self.kg.add_entity(pattern_entity)

    def get_evolution_stats(self) -> Dict[str, Any]:
        total_success = sum(1 for e in self.experiences if e.get('outcome', {}).get('success', False))
        success_rate = total_success / len(self.experiences) if self.experiences else 0

        return {
            "total_experiences": len(self.experiences),
            "patterns_discovered": len(self.patterns),
            "success_rate": success_rate,
            "evolution_velocity": len(self.experiences) / max(1, (datetime.now() - self._get_first_experience_time()).total_seconds() / 3600)
        }

    def _get_first_experience_time(self) -> datetime:
        if self.experiences:
            return self.experiences[0].get('timestamp', datetime.now())
        return datetime.now()

    def reset(self):
        self.experiences = []
        self.patterns = []

class KnowledgeIntegratedEvolution:
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.sensor = None
        self.evolution_engine = SelfEvolutionEngine(knowledge_graph)
        self.perception_buffer: List[Dict[str, Any]] = []

    def set_sensor(self, sensor):
        self.sensor = sensor

    def process_perception_and_evolve(self, perception_data: Dict[str, Any]) -> Dict[str, Any]:
        self.perception_buffer.append(perception_data)

        experience = self._perception_to_experience(perception_data)

        evolution_result = self.evolution_engine.evolve(experience)

        self._update_knowledge_from_evolution(evolution_result)

        return {
            'perception': perception_data,
            'evolution': evolution_result,
            'kg_stats': self.kg.get_statistics()
        }

    def _perception_to_experience(self, perception: Dict[str, Any]) -> Dict[str, Any]:
        skill = perception.get('perception_type', 'unknown')
        context = perception.get('context', {})
        metrics = perception.get('metrics', {})

        success = not perception.get('anomaly_detected', False)
        performance_score = perception.get('confidence', 0.8)

        return {
            'skill': skill,
            'context': context,
            'outcome': {
                'success': success,
                'performance_score': performance_score,
                'metrics': metrics
            }
        }

    def _update_knowledge_from_evolution(self, evolution_result: Dict[str, Any]):
        if evolution_result.get('status') == 'evolved':
            new_patterns = evolution_result.get('new_patterns', {}).get('patterns', [])
            for pattern in new_patterns:
                pattern_entity = KnowledgeEntity(
                    entity_type=EntityType.LEARNING_PATTERN,
                    name=f"AutoPattern_{pattern.get('skill', 'unknown')}",
                    properties={
                        'frequency': pattern.get('frequency', 1),
                        'confidence': pattern.get('confidence', 0.5),
                        'auto_generated': True
                    },
                    confidence=pattern.get('confidence', 0.5),
                    source='auto_evolution'
                )
                self.kg.add_entity(pattern_entity)

    def get_integrated_status(self) -> Dict[str, Any]:
        return {
            'evolution_stats': self.evolution_engine.get_evolution_stats(),
            'kg_statistics': self.kg.get_statistics(),
            'perception_buffer_size': len(self.perception_buffer),
            'has_sensor': self.sensor is not None
        }

    def batch_evolve(self, perceptions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results = []
        for perception in perceptions:
            result = self.process_perception_and_evolve(perception)
            results.append(result)
        return results

    def get_learning_evolution_graph(self) -> Dict[str, Any]:
        learning_entities = self.kg.get_entities_by_type(EntityType.LEARNING_PATTERN)
        learned_relations = self.kg.get_relations_by_type(RelationType.LEARNED_FROM)

        return {
            'learning_patterns': [
                {
                    'name': e.name,
                    'confidence': e.confidence,
                    'properties': e.properties
                } for e in learning_entities
            ],
            'learned_relations_count': len(learned_relations),
            'total_experiences': self.evolution_engine.get_evolution_stats()['total_experiences']
        }

class EvolutionVersionTracker:
    """进化版本追踪器"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.evolution_cycles: int = 0
        self.last_major_evolution: Optional[datetime] = None

    def record_evolution_cycle(self) -> int:
        """记录进化周期"""
        self.evolution_cycles += 1
        self.last_major_evolution = datetime.now()
        return self.evolution_cycles

    def get_evolution_health(self) -> Dict[str, Any]:
        """获取进化健康度"""
        if not self.last_major_evolution:
            return {"health_status": "never_evolved", "cycles": 0}

        time_since = (datetime.now() - self.last_major_evolution).total_seconds()
        health_score = 1.0 if time_since < 3600 else max(0.0, 1.0 - (time_since - 3600) / 86400)

        return {
            "health_status": "healthy" if health_score > 0.7 else "degraded" if health_score > 0.3 else "stale",
            "cycles": self.evolution_cycles,
            "time_since_last_evolution_seconds": time_since,
            "health_score": round(health_score, 3)
        }

class ConfidencePropagationEngine:
    """置信度传播引擎"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def propagate_confidence(self, source_entity_id: str, decay_rate: float = 0.1) -> int:
        """传播置信度到相关实体"""
        affected_count = 0
        source_entity = self.kg.get_entity(source_entity_id)
        if not source_entity:
            return 0

        related = self.kg.find_related_entities(source_entity_id, max_depth=3)
        for target_entity, relation in related:
            if relation.strength > 0:
                propagated_confidence = source_entity.confidence * relation.strength * (1 - decay_rate)
                if propagated_confidence > target_entity.confidence * 0.5:
                    target_entity.confidence = (target_entity.confidence + propagated_confidence) / 2
                    affected_count += 1

        return affected_count

    def get_confidence_chain(self, entity_id: str) -> List[Dict[str, Any]]:
        """获取置信度链"""
        chain = []
        entity = self.kg.get_entity(entity_id)
        if not entity:
            return chain

        chain.append({
            "entity_id": entity_id,
            "name": entity.name,
            "confidence": entity.confidence,
            "level": 0
        })

        related = self.kg.find_related_entities(entity_id, max_depth=5)
        for target, relation in related:
            chain.append({
                "entity_id": target.entity_id,
                "name": target.name,
                "confidence": target.confidence,
                "level": 1,
                "via_relation": relation.relation_type.value,
                "strength": relation.strength
            })

        return chain

class AdaptiveEvolutionStrategy:
    """自适应进化策略"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        self.strategy_weights = {
            "exploration": 0.3,
            "exploitation": 0.4,
            "verification": 0.3
        }

    def select_evolution_mode(self, context: Dict[str, Any]) -> str:
        """选择进化模式"""
        quality_metrics = context.get("quality_metrics", {})
        confidence_distribution = quality_metrics.get("confidence_distribution", {})

        high_ratio = confidence_distribution.get("high", 0) / max(1, sum(confidence_distribution.values()))

        if high_ratio < 0.3:
            return "exploration"
        elif high_ratio > 0.7:
            return "exploitation"
        else:
            return "verification"

    def adjust_strategy_weights(self, performance_feedback: Dict[str, Any]):
        """调整策略权重"""
        success_rate = performance_feedback.get("success_rate", 0.5)
        adaptation_rate = 0.1

        if success_rate > 0.8:
            self.strategy_weights["exploitation"] += adaptation_rate
            self.strategy_weights["exploration"] -= adaptation_rate / 2
            self.strategy_weights["verification"] -= adaptation_rate / 2
        elif success_rate < 0.5:
            self.strategy_weights["exploration"] += adaptation_rate
            self.strategy_weights["exploitation"] -= adaptation_rate / 2
            self.strategy_weights["verification"] -= adaptation_rate / 2

        total = sum(self.strategy_weights.values())
        self.strategy_weights = {k: v / total for k, v in self.strategy_weights.items()}

    def get_strategy_weights(self) -> Dict[str, float]:
        return self.strategy_weights.copy()
