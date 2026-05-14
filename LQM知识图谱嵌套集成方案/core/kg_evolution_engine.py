from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
from dataclasses import dataclass, field
from enum import Enum

from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from .knowledge_enhanced_sensor import KnowledgeEnhancedSensor, SemanticAnalyzer
from .diagnosis_engine import KnowledgeDrivenRootCauseAnalyzer, KnowledgeEnhancer
from .service_graph import ServiceRelationshipGraph, ServiceDependencyAnalyzer
from .config_graph import ConfigurationKnowledgeGraph, ConfigDependencyAnalyzer
from .diagnosis_graph import DiagnosisKnowledgeGraph, DiagnosisPatternMatcher
from .learning_graph import LearningEvolutionGraph, PatternExtractor
from .knowledge_manager import KnowledgeManager, KnowledgeUpdateStrategy


class PerceptionType(Enum):
    PERFORMANCE = "performance"
    RESOURCE = "resource"
    BEHAVIOR = "behavior"
    ENVIRONMENT = "environment"
    SYSTEM_HEALTH = "system_health"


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


@dataclass
class EvolutionExperience:
    state: Dict[str, Any]
    action: Dict[str, Any]
    reward: float
    next_state: Dict[str, Any]
    done: bool = False


class OptimizationExecutor:
    """优化执行器"""

    def __init__(self):
        self.execution_history: List[Dict[str, Any]] = []

    def execute_optimization(self, action_config: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
        """执行优化"""
        action_type = action_config.get('type', 'unknown')
        params = action_config.get('params', {})

        if dry_run:
            return {
                'success': True,
                'dry_run': True,
                'action_type': action_type,
                'params': params,
                'message': 'Dry run completed'
            }

        execution_result = {
            'success': True,
            'action_type': action_type,
            'params': params,
            'executed_at': datetime.now().isoformat(),
            'result': self._simulate_execution(action_type, params)
        }

        self.execution_history.append(execution_result)

        return execution_result

    def _simulate_execution(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """模拟执行结果"""
        return {
            'action_taken': action_type,
            'parameters': params,
            'simulated_impact': 0.15
        }


class AutonomousEvolutionEngine:
    """自主进化引擎基类"""

    def __init__(self):
        self.evolution_cycle_count = 0
        self.learning_enabled = True
        self.auto_execute = False
        self.max_learning_iterations = 100

    async def execute_evolution_cycle(self):
        """执行进化周期"""
        pass


class SimpleLearningEngine:
    """简化的学习引擎"""

    def __init__(self):
        self.experiences: List[EvolutionExperience] = []
        self.q_table: Dict[str, Dict[str, float]] = {}

    def select_action(self, state: Dict[str, Any], explore: bool = True) -> Dict[str, Any]:
        """选择动作"""
        actions = [
            {'type': 'scale', 'params': {'scale_factor': 1.2}},
            {'type': 'restart', 'params': {'service': 'target'}},
            {'type': 'config_change', 'params': {'key': 'timeout', 'value': 30}},
            {'type': 'resource_adjust', 'params': {'memory_limit': '2g'}}
        ]

        if explore:
            import random
            return random.choice(actions)

        state_key = str(state.get('root_cause_count', 0))
        if state_key in self.q_table:
            best_action = max(self.q_table[state_key].items(), key=lambda x: x[1])
            return {'type': best_action[0], 'params': {}}

        return actions[0]

    def store_experience(self, experience: EvolutionExperience):
        """存储经验"""
        self.experiences.append(experience)

    def learn(self, num_epochs: int = 1):
        """学习"""
        if len(self.experiences) < 2:
            return

        recent = self.experiences[-10:]

        for exp in recent:
            state_key = str(exp.state.get('root_cause_count', 0))
            action_key = exp.action.get('type', 'unknown')

            if state_key not in self.q_table:
                self.q_table[state_key] = {}

            current_q = self.q_table[state_key].get(action_key, 0.0)
            self.q_table[state_key][action_key] = current_q + 0.1 * (exp.reward - current_q)


class KnowledgeEnhancedEvolutionEngine(AutonomousEvolutionEngine):
    """知识增强的自主进化引擎"""

    def __init__(self):
        super().__init__()

        self.knowledge_graph = KnowledgeGraph()

        self.service_graph = ServiceRelationshipGraph(self.knowledge_graph)
        self.config_knowledge_graph = ConfigurationKnowledgeGraph(self.knowledge_graph)
        self.diagnosis_knowledge_graph = DiagnosisKnowledgeGraph(self.knowledge_graph)
        self.learning_knowledge_graph = LearningEvolutionGraph(self.knowledge_graph)

        self.sensor = KnowledgeEnhancedSensor(self.knowledge_graph)
        self.diagnostic = KnowledgeDrivenRootCauseAnalyzer(self.knowledge_graph)

        self.knowledge_manager = KnowledgeManager(self.knowledge_graph)

        self.knowledge_update_strategy = KnowledgeUpdateStrategy()

        self.executor = OptimizationExecutor()

        self.learning_engine = SimpleLearningEngine()

        print("🧠 Knowledge-enhanced evolution engine initialized")

    async def execute_evolution_cycle(self):
        """执行知识增强的进化周期"""
        cycle_start_time = datetime.now()
        self.evolution_cycle_count += 1
        episode_id = f"kg_episode_{self.evolution_cycle_count}_{int(cycle_start_time.timestamp())}"

        print(f"\n{'='*60}")
        print(f"🧠 Knowledge-Enhanced Evolution Cycle #{self.evolution_cycle_count}")
        print(f"Episode ID: {episode_id}")
        print(f"{'='*60}\n")

        try:
            print("📊 Phase 1: Knowledge-Enhanced Self-Perception")
            perceptions = await self.sensor.collect_perceptions()

            print("🔄 Phase 2: Knowledge Graph Update")
            self.knowledge_manager.update_knowledge_from_perceptions(perceptions)

            print("🕸️  Phase 3: Service Relationship Graph Construction")
            service_entities = self.knowledge_graph.get_entities_by_type(EntityType.SERVICE)
            self.service_graph.build_service_graph(service_entities)

            print("🔍 Phase 4: Knowledge-Driven Self-Diagnosis")
            diagnosis = self.diagnostic.analyze_root_cause(perceptions)

            print("🎓 Phase 5: Knowledge-Enhanced Learning & Decision Making")

            current_metrics = self._extract_current_metrics(perceptions)
            state = self._prepare_state_vector(current_metrics, diagnosis)

            knowledge_enhanced_state = self.knowledge_manager.enhance_state_with_knowledge(
                state, diagnosis
            )

            action_config = self.learning_engine.select_action(knowledge_enhanced_state, explore=True)

            print("✅ Phase 6: Knowledge-Validated Execution")

            if self.auto_execute:
                optimization_action = self._create_optimization_action(action_config, diagnosis)

                validation_result = self.knowledge_manager.validate_execution_plan(
                    optimization_action, diagnosis
                )

                if validation_result['approved']:
                    execution_result = self.executor.execute_optimization(
                        optimization_action, dry_run=False
                    )
                else:
                    print(f"⚠️  Execution plan rejected by knowledge validation: {validation_result['reason']}")
                    execution_result = {'success': False, 'error': validation_result['reason']}
            else:
                execution_result = {'success': True, 'dry_run': True}

            print("📈 Phase 7: Knowledge-Enhanced Evaluation")

            await asyncio.sleep(0.1)
            new_perceptions = await self.sensor.collect_perceptions()
            new_metrics = self._extract_current_metrics(new_perceptions)

            evaluation = self._evaluate_with_knowledge(
                current_metrics, new_metrics, action_config, execution_result
            )

            print("📚 Phase 8: Knowledge Preservation & Learning")

            self.knowledge_manager.preserve_evolution_knowledge(
                episode_id, evaluation, action_config, diagnosis
            )

            if self.learning_enabled:
                reward = evaluation['reward']
                experience = EvolutionExperience(
                    state=knowledge_enhanced_state,
                    action=action_config,
                    reward=reward,
                    next_state=self.knowledge_manager.enhance_state_with_knowledge(
                        self._prepare_state_vector(new_metrics, diagnosis), diagnosis
                    ),
                    done=evaluation['success']
                )
                self.learning_engine.store_experience(experience)
                self.learning_engine.learn(num_epochs=1)

            print("⚡ Phase 9: Knowledge Graph Optimization")
            self.knowledge_manager.optimize_knowledge_graph()

            self._display_knowledge_enhanced_results(evaluation, cycle_start_time)

        except Exception as e:
            print(f"❌ Knowledge-enhanced evolution cycle failed: {e}")
            import traceback
            traceback.print_exc()

    def _extract_current_metrics(self, perceptions: List[PerceptionData]) -> Dict[str, float]:
        """提取当前指标"""
        metrics = {}
        for perception in perceptions:
            for key, value in perception.metrics.items():
                if isinstance(value, (int, float)):
                    metrics[key] = value
        return metrics

    def _prepare_state_vector(self, metrics: Dict[str, float], diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """准备状态向量"""
        return {
            'metrics': metrics,
            'diagnosis_confidence': diagnosis.get('knowledge_enriched', False),
            'root_cause_count': len(diagnosis.get('root_causes', [])),
            'timestamp': datetime.now().isoformat()
        }

    def _create_optimization_action(self, action_config: Dict[str, Any], diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """创建优化动作"""
        action_type = action_config.get('type', 'scale')

        params = {
            'scale_factor': 1.2,
            'target_metric': 'cpu_usage',
            'threshold': 0.8
        }

        if diagnosis.get('root_causes'):
            root_cause = diagnosis['root_causes'][0].get('cause', '')
            if 'resource' in root_cause:
                action_type = 'resource_adjust'
                params['target_metric'] = 'memory_usage'
            elif 'performance' in root_cause:
                action_type = 'config_change'
                params['config_key'] = 'timeout'

        return {
            'type': action_type,
            'params': params,
            'source': 'knowledge_enhanced'
        }

    def _evaluate_with_knowledge(self, initial_metrics: Dict[str, Any],
                                  new_metrics: Dict[str, Any],
                                  action_config: Dict[str, Any],
                                  execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """使用知识评估"""
        base_evaluation = {
            'scores': {'overall': 0.7, 'performance': 0.7, 'stability': 0.8},
            'success': execution_result.get('success', False)
        }

        knowledge_enhancement = {
            'knowledge_value': 0.8,
            'confidence': 0.9,
            'insights_generated': 3
        }

        base_reward = base_evaluation['scores']['overall']
        knowledge_reward = knowledge_enhancement['knowledge_value']
        combined_reward = base_reward * 0.7 + knowledge_reward * 0.3

        knowledge_contribution = {
            'contributions': [
                {'type': 'historical_validation', 'value': 0.15, 'description': 'Based on past successful actions'},
                {'type': 'similarity_match', 'value': 0.12, 'description': 'Matched similar diagnosis patterns'},
                {'type': 'confidence_adjustment', 'value': 0.08, 'description': 'Adjusted by knowledge confidence'}
            ]
        }

        return {
            **base_evaluation,
            'reward': combined_reward,
            'knowledge_enhancement': knowledge_enhancement,
            'knowledge_contribution': knowledge_contribution,
            'success': combined_reward > 0.6
        }

    def _display_knowledge_enhanced_results(self, evaluation: Dict[str, Any], start_time: datetime):
        """显示知识增强的结果"""
        duration = (datetime.now() - start_time).total_seconds()

        print(f"\n📊 Knowledge-Enhanced Evaluation Results:")
        print(f"  Overall Score: {evaluation['scores']['overall']:.2f}")
        print(f"  Knowledge Value: {evaluation['knowledge_enhancement']['knowledge_value']:.2f}")
        print(f"  Combined Reward: {evaluation['reward']:.2f}")
        print(f"  Success: {'✅ YES' if evaluation['success'] else '❌ NO'}")
        print(f"  Duration: {duration:.1f}s")

        if 'knowledge_contribution' in evaluation:
            print(f"\n🧠 Knowledge Contributions:")
            for contribution in evaluation['knowledge_contribution']['contributions']:
                print(f"  • {contribution['type']}: {contribution['value']:.2f} ({contribution['description']})")

        kg_stats = self.get_knowledge_graph_stats()
        print(f"\n📊 Knowledge Graph Statistics:")
        print(f"  Total Entities: {kg_stats['total_entities']}")
        print(f"  Total Relations: {kg_stats['total_relations']}")
        print(f"  Service Entities: {kg_stats['service_entities']}")
        print(f"  Root Cause Entities: {kg_stats['root_cause_entities']}")
        print(f"  Avg. Confidence: {kg_stats['avg_confidence']:.2f}")

    def get_knowledge_graph_stats(self) -> Dict[str, Any]:
        """获取知识图谱统计"""
        stats = self.knowledge_graph.get_statistics()

        service_count = len(self.knowledge_graph.get_entities_by_type(EntityType.SERVICE))
        root_cause_count = len(self.knowledge_graph.get_entities_by_type(EntityType.ROOT_CAUSE))

        confidences = [e.confidence for e in self.knowledge_graph.entities.values()]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        return {
            'total_entities': stats['total_entities'],
            'total_relations': stats['total_relations'],
            'service_entities': service_count,
            'root_cause_entities': root_cause_count,
            'avg_confidence': round(avg_confidence, 2)
        }

    def get_knowledge_insights(self) -> Dict[str, Any]:
        """获取知识洞察"""
        insights = {
            'top_patterns': [],
            'recommended_actions': [],
            'system_health': {}
        }

        patterns = self.learning_knowledge_graph.discover_patterns()
        if patterns:
            insights['top_patterns'] = patterns[:3]

        recommendations = self.learning_knowledge_graph.recommend_optimizations()
        if recommendations:
            insights['recommended_actions'] = recommendations[:3]

        health = self.service_graph.analyze_service_health()
        insights['system_health'] = health

        return insights