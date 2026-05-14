from typing import Dict, List, Any, Optional, Type
from datetime import datetime

from ..core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from ..core.service_graph import ServiceRelationshipGraph
from ..core.config_graph import ConfigurationKnowledgeGraph
from ..core.diagnosis_graph import DiagnosisKnowledgeGraph
from ..core.learning_graph import LearningEvolutionGraph
from ..core.knowledge_enhanced_sensor import KnowledgeEnhancedSensor
from ..core.diagnosis_engine import KnowledgeDrivenRootCauseAnalyzer
from ..core.kg_evolution_engine import KnowledgeEnhancedEvolutionEngine, AutonomousEvolutionEngine
from ..core.knowledge_manager import KnowledgeManager

from .deployment_config import DeploymentConfig, get_default_development_config


class KnowledgeIntegrationGuide:
    """知识集成指南"""

    @staticmethod
    def integrate_knowledge_graph(existing_framework: AutonomousEvolutionEngine) -> KnowledgeEnhancedEvolutionEngine:
        """将知识图谱集成到现有框架"""

        print("🚀 Starting knowledge graph integration...")

        kg_engine = KnowledgeEnhancedEvolutionEngine()

        kg_engine.evolution_cycle_count = getattr(existing_framework, 'evolution_cycle_count', 0)
        kg_engine.learning_enabled = getattr(existing_framework, 'learning_enabled', True)
        kg_engine.auto_execute = getattr(existing_framework, 'auto_execute', False)

        print("🔄 Extracting initial knowledge from existing system...")
        KnowledgeIntegrationGuide._extract_initial_knowledge(kg_engine, existing_framework)

        print("🕸️  Building initial service relationship graph...")
        KnowledgeIntegrationGuide._build_initial_service_graph(kg_engine)

        print("✅ Validating knowledge integration...")
        validation_result = KnowledgeIntegrationGuide._validate_knowledge_graph(kg_engine)

        if validation_result['valid']:
            print("🎉 Knowledge graph integration completed successfully!")
            print(f"   Initial entities: {validation_result['entity_count']}")
            print(f"   Initial relations: {validation_result['relation_count']}")
        else:
            print("⚠️  Knowledge graph validation failed:")
            for error in validation_result['errors']:
                print(f"   - {error}")
            raise ValueError("Knowledge integration validation failed")

        return kg_engine

    @staticmethod
    def _extract_initial_knowledge(kg_engine: KnowledgeEnhancedEvolutionEngine,
                                   existing_framework: AutonomousEvolutionEngine):
        """从现有系统提取初始知识"""
        kg_engine.knowledge_graph = KnowledgeGraph()

        if hasattr(existing_framework, 'knowledge_graph') and existing_framework.knowledge_graph:
            existing_kg = existing_framework.knowledge_graph
            for entity_id, entity in existing_kg.entities.items():
                kg_engine.knowledge_graph.add_entity(entity)
            for relation_id, relation in existing_kg.relations.items():
                try:
                    kg_engine.knowledge_graph.add_relation(relation)
                except ValueError:
                    pass

        kg_engine.service_graph = ServiceRelationshipGraph(kg_engine.knowledge_graph)
        kg_engine.config_knowledge_graph = ConfigurationKnowledgeGraph(kg_engine.knowledge_graph)
        kg_engine.diagnosis_knowledge_graph = DiagnosisKnowledgeGraph(kg_engine.knowledge_graph)
        kg_engine.learning_knowledge_graph = LearningEvolutionGraph(kg_engine.knowledge_graph)

        kg_engine.sensor = KnowledgeEnhancedSensor(kg_engine.knowledge_graph)
        kg_engine.diagnostic = KnowledgeDrivenRootCauseAnalyzer(kg_engine.knowledge_graph)
        kg_engine.knowledge_manager = KnowledgeManager(kg_engine.knowledge_graph)

    @staticmethod
    def _build_initial_service_graph(kg_engine: KnowledgeEnhancedEvolutionEngine):
        """构建初始服务关系图谱"""
        services = kg_engine.knowledge_graph.get_entities_by_type(EntityType.SERVICE)
        if services:
            kg_engine.service_graph.build_service_graph(services)

    @staticmethod
    def _validate_knowledge_graph(kg_engine: KnowledgeEnhancedEvolutionEngine) -> Dict[str, Any]:
        """验证知识图谱"""
        errors = []
        stats = kg_engine.knowledge_graph.get_statistics()

        entity_count = stats['total_entities']
        relation_count = stats['total_relations']

        if entity_count == 0:
            errors.append("No entities found in knowledge graph")

        if hasattr(kg_engine, 'sensor') and kg_engine.sensor is None:
            errors.append("Sensor not properly initialized")

        if hasattr(kg_engine, 'diagnostic') and kg_engine.diagnostic is None:
            errors.append("Diagnostic engine not properly initialized")

        return {
            'valid': len(errors) == 0,
            'entity_count': entity_count,
            'relation_count': relation_count,
            'errors': errors
        }

    @staticmethod
    def migration_strategy() -> Dict[str, Any]:
        """迁移策略"""
        return {
            'phase1': {
                'name': "Knowledge Foundation",
                'duration': "1-2 weeks",
                'tasks': [
                    "Deploy graph database infrastructure",
                    "Implement core knowledge graph APIs",
                    "Extract and import initial service topology",
                    "Set up knowledge collection from existing monitoring"
                ],
                'milestones': [
                    "Knowledge graph can store 1000+ entities",
                    "Basic CRUD operations working",
                    "Initial service topology imported"
                ]
            },
            'phase2': {
                'name': "Intelligent Enhancement",
                'duration': "2-3 weeks",
                'tasks': [
                    "Integrate knowledge graph with perception layer",
                    "Implement knowledge-driven diagnosis",
                    "Add knowledge validation to execution pipeline",
                    "Build knowledge-based recommendation engine"
                ],
                'milestones': [
                    "Perception layer enhanced with semantic analysis",
                    "Diagnosis accuracy improved by 20%",
                    "Knowledge validation integrated into execution"
                ]
            },
            'phase3': {
                'name': "Autonomous Learning",
                'duration': "3-4 weeks",
                'tasks': [
                    "Implement knowledge preservation mechanisms",
                    "Build knowledge quality optimization",
                    "Add predictive analytics capabilities",
                    "Enable cross-service knowledge sharing"
                ],
                'milestones': [
                    "Evolution cycle success rate > 80%",
                    "Knowledge graph auto-optimization working",
                    "Predictive recommendations available"
                ]
            },
            'phase4': {
                'name': "Continuous Evolution",
                'duration': "Ongoing",
                'tasks': [
                    "Automated knowledge graph optimization",
                    "Advanced knowledge fusion techniques",
                    "Explainable AI for knowledge decisions",
                    "Knowledge-driven capacity planning"
                ],
                'milestones': [
                    "Self-optimization cycle < 1 hour",
                    "Knowledge decisions explainable",
                    "Capacity predictions accurate within 10%"
                ]
            }
        }

    @staticmethod
    def get_integration_checklist() -> List[str]:
        """获取集成检查清单"""
        return [
            "☐ Graph database deployed and accessible",
            "☐ Core knowledge graph APIs implemented",
            "☐ Initial service entities imported",
            "☐ Service relationship graph built",
            "☐ Knowledge-enhanced sensor integrated",
            "☐ Knowledge-driven diagnosis working",
            "☐ Evolution engine connected to knowledge graph",
            "☐ Knowledge validation in execution pipeline",
            "☐ Knowledge preservation mechanisms active",
            "☐ Monitoring and metrics configured",
            "☐ Backup and recovery procedures tested",
            "☐ Team trained on knowledge graph operations"
        ]


class SystemIntegrator:
    """系统集成器"""

    def __init__(self, config: Optional[DeploymentConfig] = None):
        self.config = config or get_default_development_config()
        self.kg_engine: Optional[KnowledgeEnhancedEvolutionEngine] = None

    def setup_development_environment(self) -> bool:
        """设置开发环境"""
        print("🔧 Setting up development environment...")

        try:
            self.kg_engine = KnowledgeEnhancedEvolutionEngine()

            self.kg_engine.knowledge_graph = KnowledgeGraph()
            self.kg_engine.service_graph = ServiceRelationshipGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.config_knowledge_graph = ConfigurationKnowledgeGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.diagnosis_knowledge_graph = DiagnosisKnowledgeGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.learning_knowledge_graph = LearningEvolutionGraph(self.kg_engine.knowledge_graph)

            self.kg_engine.sensor = KnowledgeEnhancedSensor(self.kg_engine.knowledge_graph)
            self.kg_engine.diagnostic = KnowledgeDrivenRootCauseAnalyzer(self.kg_engine.knowledge_graph)
            self.kg_engine.knowledge_manager = KnowledgeManager(self.kg_engine.knowledge_graph)

            print("✅ Development environment ready!")
            return True

        except Exception as e:
            print(f"❌ Setup failed: {e}")
            return False

    def setup_production_environment(self) -> bool:
        """设置生产环境"""
        print("🏭 Setting up production environment...")

        self.config.mode = "production"
        self.config.evolution.auto_execute = True
        self.config.storage.backup_enabled = True

        try:
            self.kg_engine = KnowledgeEnhancedEvolutionEngine()

            self.kg_engine.knowledge_graph = KnowledgeGraph()
            self.kg_engine.service_graph = ServiceRelationshipGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.config_knowledge_graph = ConfigurationKnowledgeGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.diagnosis_knowledge_graph = DiagnosisKnowledgeGraph(self.kg_engine.knowledge_graph)
            self.kg_engine.learning_knowledge_graph = LearningEvolutionGraph(self.kg_engine.knowledge_graph)

            self.kg_engine.sensor = KnowledgeEnhancedSensor(self.kg_engine.knowledge_graph)
            self.kg_engine.diagnostic = KnowledgeDrivenRootCauseAnalyzer(self.kg_engine.knowledge_graph)
            self.kg_engine.knowledge_manager = KnowledgeManager(self.kg_engine.knowledge_graph)

            self.kg_engine.auto_execute = True
            self.kg_engine.learning_enabled = True

            print("✅ Production environment ready!")
            print("⚠️  AUTO-EXECUTE mode enabled - ensure safety measures!")

            return True

        except Exception as e:
            print(f"❌ Setup failed: {e}")
            return False

    def verify_installation(self) -> Dict[str, Any]:
        """验证安装"""
        verification = {
            'knowledge_graph': False,
            'service_graph': False,
            'config_graph': False,
            'diagnosis_graph': False,
            'learning_graph': False,
            'sensor': False,
            'diagnostic': False,
            'knowledge_manager': False,
            'evolution_engine': False
        }

        if not self.kg_engine:
            verification['error'] = "Engine not initialized"
            return verification

        verification['knowledge_graph'] = self.kg_engine.knowledge_graph is not None
        verification['service_graph'] = self.kg_engine.service_graph is not None
        verification['config_graph'] = self.kg_engine.config_knowledge_graph is not None
        verification['diagnosis_graph'] = self.kg_engine.diagnosis_knowledge_graph is not None
        verification['learning_graph'] = self.kg_engine.learning_knowledge_graph is not None
        verification['sensor'] = self.kg_engine.sensor is not None
        verification['diagnostic'] = self.kg_engine.diagnostic is not None
        verification['knowledge_manager'] = self.kg_engine.knowledge_manager is not None
        verification['evolution_engine'] = self.kg_engine is not None

        verification['all_passed'] = all([
            v for k, v in verification.items() if k != 'error' and k != 'all_passed'
        ])

        return verification