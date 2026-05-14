from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum
import os


class DeploymentMode(Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class StorageBackend(Enum):
    IN_MEMORY = "in_memory"
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    NEO4J = "neo4j"
    MIXED = "mixed"


@dataclass
class DatabaseConfig:
    host: str = "localhost"
    port: int = 5432
    username: str = "lqm_user"
    password: str = ""
    database: str = "lqm_knowledge"
    connection_pool_size: int = 10


@dataclass
class StorageConfig:
    backend: StorageBackend = StorageBackend.SQLITE
    data_dir: str = "./data"
    relational_db_path: str = "./data/lqm.db"
    graph_db_path: str = "./data/knowledge_graph.gml"
    vector_db_path: str = "./data/vectors.json"
    auto_save_interval: int = 300
    backup_enabled: bool = True
    backup_dir: str = "./data/backups"
    database_config: Optional[DatabaseConfig] = None


@dataclass
class KnowledgeGraphConfig:
    max_entities: int = 10000
    max_relations: int = 50000
    confidence_threshold: float = 0.3
    auto_merge_enabled: bool = True
    merge_similarity_threshold: float = 0.85
    pruning_interval: int = 3600
    cache_size: int = 1000


@dataclass
class EvolutionConfig:
    enabled: bool = True
    auto_execute: bool = False
    learning_enabled: bool = True
    max_experiences: int = 10000
    exploration_rate: float = 0.2
    learning_rate: float = 0.1
    discount_factor: float = 0.95
    target_update_interval: int = 100


@dataclass
class SensorConfig:
    collection_interval: int = 60
    perception_buffer_size: int = 1000
    anomaly_detection_enabled: bool = True
    semantic_analysis_enabled: bool = True
    context_window_size: int = 10


@dataclass
class DiagnosisConfig:
    knowledge_validation_enabled: bool = True
    historical_data_lookup: bool = True
    pattern_matching_enabled: bool = True
    auto_diagnosis_enabled: bool = True
    confidence_threshold: float = 0.6


@dataclass
class ServiceConfig:
    host: str = "0.0.0.0"
    port: int = 8080
    workers: int = 4
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    cors_enabled: bool = True
    auth_enabled: bool = False


@dataclass
class DeploymentConfig:
    mode: DeploymentMode = DeploymentMode.DEVELOPMENT
    environment: str = "development"
    version: str = "1.0.0"

    storage: StorageConfig = field(default_factory=StorageConfig)
    knowledge_graph: KnowledgeGraphConfig = field(default_factory=KnowledgeGraphConfig)
    evolution: EvolutionConfig = field(default_factory=EvolutionConfig)
    sensor: SensorConfig = field(default_factory=SensorConfig)
    diagnosis: DiagnosisConfig = field(default_factory=DiagnosisConfig)
    service: ServiceConfig = field(default_factory=ServiceConfig)

    monitoring_enabled: bool = True
    metrics_port: int = 9090

    def get_config_dict(self) -> Dict[str, Any]:
        return {
            'mode': self.mode.value,
            'environment': self.environment,
            'version': self.version,
            'storage': {
                'backend': self.storage.backend.value,
                'data_dir': self.storage.data_dir,
                'auto_save_interval': self.storage.auto_save_interval
            },
            'knowledge_graph': {
                'max_entities': self.knowledge_graph.max_entities,
                'max_relations': self.knowledge_graph.max_relations,
                'confidence_threshold': self.knowledge_graph.confidence_threshold
            },
            'evolution': {
                'enabled': self.evolution.enabled,
                'auto_execute': self.evolution.auto_execute,
                'learning_enabled': self.evolution.learning_enabled
            }
        }

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'DeploymentConfig':
        config = cls()

        if 'mode' in config_dict:
            config.mode = DeploymentMode(config_dict['mode'])
        if 'environment' in config_dict:
            config.environment = config_dict['environment']
        if 'version' in config_dict:
            config.version = config_dict['version']

        if 'storage' in config_dict:
            storage_cfg = config_dict['storage']
            config.storage = StorageConfig(
                backend=StorageBackend(storage_cfg.get('backend', 'sqlite')),
                data_dir=storage_cfg.get('data_dir', './data'),
                relational_db_path=storage_cfg.get('relational_db_path', './data/lqm.db'),
                graph_db_path=storage_cfg.get('graph_db_path', './data/knowledge_graph.gml')
            )

        if 'evolution' in config_dict:
            evo_cfg = config_dict['evolution']
            config.evolution = EvolutionConfig(
                enabled=evo_cfg.get('enabled', True),
                auto_execute=evo_cfg.get('auto_execute', False),
                learning_enabled=evo_cfg.get('learning_enabled', True)
            )

        return config


def get_default_development_config() -> DeploymentConfig:
    return DeploymentConfig(
        mode=DeploymentMode.DEVELOPMENT,
        environment="development",
        storage=StorageConfig(
            backend=StorageBackend.IN_MEMORY,
            data_dir="./data"
        ),
        evolution=EvolutionConfig(
            enabled=True,
            auto_execute=False,
            learning_enabled=True
        )
    )


def get_default_production_config() -> DeploymentConfig:
    return DeploymentConfig(
        mode=DeploymentMode.PRODUCTION,
        environment="production",
        storage=StorageConfig(
            backend=StorageBackend.SQLITE,
            data_dir="/var/lib/lqm/data",
            relational_db_path="/var/lib/lqm/data/lqm.db",
            graph_db_path="/var/lib/lqm/data/knowledge_graph.gml",
            backup_enabled=True,
            backup_dir="/var/lib/lqm/backups"
        ),
        knowledge_graph=KnowledgeGraphConfig(
            max_entities=100000,
            max_relations=500000,
            confidence_threshold=0.4
        ),
        evolution=EvolutionConfig(
            enabled=True,
            auto_execute=True,
            learning_enabled=True,
            exploration_rate=0.1
        ),
        service=ServiceConfig(
            workers=16,
            log_level="WARNING"
        ),
        monitoring_enabled=True
    )