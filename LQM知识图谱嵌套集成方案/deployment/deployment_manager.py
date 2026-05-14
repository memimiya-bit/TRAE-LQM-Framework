from typing import Dict, List, Any, Optional
import os
import json
from datetime import datetime

from ..core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, EntityType
from ..core.service_graph import ServiceRelationshipGraph
from ..core.config_graph import ConfigurationKnowledgeGraph
from ..core.diagnosis_graph import DiagnosisKnowledgeGraph
from ..core.learning_graph import LearningEvolutionGraph
from ..core.knowledge_enhanced_sensor import KnowledgeEnhancedSensor
from ..core.diagnosis_engine import KnowledgeDrivenRootCauseAnalyzer
from ..core.kg_evolution_engine import KnowledgeEnhancedEvolutionEngine
from ..core.knowledge_manager import KnowledgeManager

from .deployment_config import (
    DeploymentConfig,
    DeploymentMode,
    StorageBackend,
    get_default_development_config,
    get_default_production_config
)


class StorageManager:
    """存储管理器"""

    def __init__(self, config: DeploymentConfig):
        self.config = config
        self.knowledge_graph = KnowledgeGraph()

    def initialize_storage(self) -> bool:
        """初始化存储"""
        if self.config.storage.backend == StorageBackend.IN_MEMORY:
            print("📦 Using in-memory storage")
            return True

        os.makedirs(self.config.storage.data_dir, exist_ok=True)

        if self.config.storage.relational_db_path:
            os.makedirs(os.path.dirname(self.config.storage.relational_db_path), exist_ok=True)

        if self.config.storage.backup_enabled:
            os.makedirs(self.config.storage.backup_dir, exist_ok=True)

        print(f"📦 Storage initialized: {self.config.storage.backend.value}")
        return True

    def load_existing_data(self) -> bool:
        """加载已有数据"""
        data_dir = self.config.storage.data_dir
        kg_export_file = os.path.join(data_dir, "knowledge_graph_export.json")

        if os.path.exists(kg_export_file):
            try:
                with open(kg_export_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._restore_knowledge_graph(data)
                    print(f"✅ Loaded existing knowledge graph: {len(data.get('entities', []))} entities")
                    return True
            except Exception as e:
                print(f"⚠️  Failed to load existing data: {e}")

        return False

    def _restore_knowledge_graph(self, data: Dict[str, Any]):
        """恢复知识图谱"""
        for entity_data in data.get('entities', []):
            entity = KnowledgeEntity(
                entity_id=entity_data['entity_id'],
                entity_type=EntityType(entity_data['entity_type']),
                name=entity_data['name'],
                properties=entity_data.get('properties', {}),
                confidence=entity_data.get('confidence', 1.0)
            )
            self.knowledge_graph.add_entity(entity)

    def save_state(self) -> bool:
        """保存状态"""
        if self.config.storage.backend == StorageBackend.IN_MEMORY:
            return True

        os.makedirs(self.config.storage.data_dir, exist_ok=True)
        kg_export_file = os.path.join(self.config.storage.data_dir, "knowledge_graph_export.json")

        try:
            export_data = self.knowledge_graph.export_graph()
            with open(kg_export_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            print(f"✅ Knowledge graph saved: {len(export_data.get('entities', []))} entities")
            return True
        except Exception as e:
            print(f"❌ Failed to save state: {e}")
            return False


class DeploymentManager:
    """部署管理器"""

    def __init__(self, config: Optional[DeploymentConfig] = None):
        self.config = config or get_default_development_config()
        self.storage_manager = StorageManager(self.config)

        self.knowledge_graph: Optional[KnowledgeGraph] = None
        self.service_graph: Optional[ServiceRelationshipGraph] = None
        self.config_graph: Optional[ConfigurationKnowledgeGraph] = None
        self.diagnosis_graph: Optional[DiagnosisKnowledgeGraph] = None
        self.learning_graph: Optional[LearningEvolutionGraph] = None

        self.sensor: Optional[KnowledgeEnhancedSensor] = None
        self.diagnostic: Optional[KnowledgeDrivenRootCauseAnalyzer] = None
        self.evolution_engine: Optional[KnowledgeEnhancedEvolutionEngine] = None
        self.knowledge_manager: Optional[KnowledgeManager] = None

        self.is_initialized = False
        self.is_running = False

    def initialize(self) -> bool:
        """初始化系统"""
        if self.is_initialized:
            print("⚠️  System already initialized")
            return True

        print(f"\n{'='*60}")
        print(f"🚀 LQM Knowledge-Enhanced Framework Initialization")
        print(f"Mode: {self.config.mode.value}")
        print(f"{'='*60}\n")

        print("📦 Phase 1: Storage Initialization")
        if not self.storage_manager.initialize_storage():
            print("❌ Storage initialization failed")
            return False

        print("📊 Phase 2: Knowledge Graph Initialization")
        self.knowledge_graph = self.storage_manager.knowledge_graph

        print("🔧 Phase 3: Application Layer Initialization")
        self._initialize_application_layer()

        print("🎓 Phase 4: Evolution Engine Initialization")
        self._initialize_evolution_engine()

        print("📚 Phase 5: Loading Existing Knowledge")
        self.storage_manager.load_existing_data()

        self.is_initialized = True
        print(f"\n✅ Initialization complete!")
        print(f"   Mode: {self.config.mode.value}")
        print(f"   Storage: {self.config.storage.backend.value}")

        return True

    def _initialize_application_layer(self):
        """初始化应用层"""
        self.service_graph = ServiceRelationshipGraph(self.knowledge_graph)
        self.config_graph = ConfigurationKnowledgeGraph(self.knowledge_graph)
        self.diagnosis_graph = DiagnosisKnowledgeGraph(self.knowledge_graph)
        self.learning_graph = LearningEvolutionGraph(self.knowledge_graph)

        self.sensor = KnowledgeEnhancedSensor(self.knowledge_graph)
        self.diagnostic = KnowledgeDrivenRootCauseAnalyzer(self.knowledge_graph)
        self.knowledge_manager = KnowledgeManager(self.knowledge_graph)

        print("   ✓ Service Graph initialized")
        print("   ✓ Config Graph initialized")
        print("   ✓ Diagnosis Graph initialized")
        print("   ✓ Learning Graph initialized")
        print("   ✓ Enhanced Sensor initialized")
        print("   ✓ Diagnosis Engine initialized")

    def _initialize_evolution_engine(self):
        """初始化进化引擎"""
        self.evolution_engine = KnowledgeEnhancedEvolutionEngine()

        self.evolution_engine.knowledge_graph = self.knowledge_graph
        self.evolution_engine.service_graph = self.service_graph
        self.evolution_engine.config_knowledge_graph = self.config_graph
        self.evolution_engine.diagnosis_knowledge_graph = self.diagnosis_graph
        self.evolution_engine.learning_knowledge_graph = self.learning_graph
        self.evolution_engine.sensor = self.sensor
        self.evolution_engine.diagnostic = self.diagnostic
        self.evolution_engine.knowledge_manager = self.knowledge_manager

        self.evolution_engine.auto_execute = self.config.evolution.auto_execute
        self.evolution_engine.learning_enabled = self.config.evolution.learning_enabled

        print("   ✓ Knowledge-Enhanced Evolution Engine initialized")

    async def start(self) -> bool:
        """启动系统"""
        if not self.is_initialized:
            print("❌ System not initialized. Call initialize() first.")
            return False

        if self.is_running:
            print("⚠️  System already running")
            return True

        print("\n🚀 Starting LQM Knowledge-Enhanced Framework...")
        self.is_running = True

        if self.config.evolution.enabled:
            print("🎓 Evolution engine: ENABLED")
            if self.config.evolution.auto_execute:
                print("⚠️  AUTO-EXECUTE: ENABLED (production mode)")

        return True

    async def stop(self) -> bool:
        """停止系统"""
        if not self.is_running:
            return True

        print("\n🛑 Stopping LQM Knowledge-Enhanced Framework...")

        print("💾 Saving current state...")
        self.storage_manager.save_state()

        self.is_running = False
        print("✅ System stopped")

        return True

    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        status = {
            'initialized': self.is_initialized,
            'running': self.is_running,
            'mode': self.config.mode.value,
            'timestamp': datetime.now().isoformat()
        }

        if self.knowledge_graph:
            kg_stats = self.knowledge_graph.get_statistics()
            status['knowledge_graph'] = {
                'entities': kg_stats['total_entities'],
                'relations': kg_stats['total_relations'],
                'entity_types': kg_stats.get('entity_types', 0),
                'relation_types': kg_stats.get('relation_types', 0)
            }

        if self.evolution_engine:
            status['evolution_engine'] = {
                'enabled': self.config.evolution.enabled,
                'auto_execute': self.evolution_engine.auto_execute,
                'learning_enabled': self.evolution_engine.learning_enabled,
                'cycle_count': self.evolution_engine.evolution_cycle_count
            }

        return status

    def export_deployment_config(self, output_path: str = "./deployment_config.json"):
        """导出部署配置"""
        config_dict = self.config.get_config_dict()

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, ensure_ascii=False, indent=2)

        print(f"✅ Deployment config exported to {output_path}")


def create_deployment_manager(mode: str = "development") -> DeploymentManager:
    """创建部署管理器"""
    if mode == "production":
        config = get_default_production_config()
    else:
        config = get_default_development_config()

    return DeploymentManager(config)