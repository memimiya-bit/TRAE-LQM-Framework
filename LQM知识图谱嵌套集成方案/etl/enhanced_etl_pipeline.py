from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Generator, AsyncGenerator
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
from abc import ABC, abstractmethod

class DataSourceType(Enum):
    RELATIONAL_DB = "relational_db"
    API_INTERFACE = "api_interface"
    FILE_LOG = "file_log"
    MESSAGE_QUEUE = "message_queue"

class ETLStage(Enum):
    PREPROCESS = "preprocess"
    EXTRACT = "extract"
    TRANSFORM = "transform"
    ENRICH = "enrich"
    LOAD = "load"

class PipelineStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    HEALING = "healing"

@dataclass
class DataSource:
    source_id: str
    source_type: DataSourceType
    config: Dict[str, Any]
    enabled: bool = True

@dataclass
class ETLRecord:
    record_id: str
    source_id: str
    stage: ETLStage
    timestamp: datetime
    data: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    quality_score: float = 1.0
    processed_stages: List[ETLStage] = field(default_factory=list)

@dataclass
class ETLMetrics:
    records_processed: int = 0
    records_failed: int = 0
    records_healed: int = 0
    last_update: datetime = field(default_factory=datetime.now)
    stage_latencies: Dict[str, float] = field(default_factory=dict)
    quality_scores: List[float] = field(default_factory=list)
    cache_hits: int = 0
    cache_misses: int = 0

class BaseDataSourceConnector(ABC):
    def __init__(self, source: DataSource):
        self.source = source
        self.connection = None

    @abstractmethod
    def connect(self) -> bool:
        pass

    @abstractmethod
    def extract(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def extract_stream(self, query: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        pass

    @abstractmethod
    def disconnect(self):
        pass

class MCPRelationalDBConnector(BaseDataSourceConnector):
    def connect(self) -> bool:
        print(f"[MCP] 连接到关系数据库: {self.source.source_id}")
        return True

    def extract(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        print(f"[MCP] 执行查询: {query}")
        return [{"id": 1, "name": "test"}, {"id": 2, "name": "demo"}]

    def extract_stream(self, query: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        for item in self.extract(query):
            yield item

    def disconnect(self):
        print(f"[MCP] 断开数据库连接: {self.source.source_id}")

class AsyncAPIConnector(BaseDataSourceConnector):
    def connect(self) -> bool:
        print(f"[API] 连接到API接口: {self.source.source_id}")
        return True

    def extract(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        print(f"[API] 异步请求数据: {query}")
        return [{"api_id": "x1", "value": 100}, {"api_id": "x2", "value": 200}]

    def extract_stream(self, query: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        for item in self.extract(query):
            yield item

    def disconnect(self):
        print(f"[API] 断开API连接: {self.source.source_id}")

class FileLogConnector(BaseDataSourceConnector):
    def connect(self) -> bool:
        print(f"[FILE] 打开文件流: {self.source.source_id}")
        return True

    def extract(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        print(f"[FILE] 读取日志文件: {query}")
        return [{"log_line": "error at 2024-01-01", "level": "ERROR"}, 
                {"log_line": "info at 2024-01-01", "level": "INFO"}]

    def extract_stream(self, query: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        for item in self.extract(query):
            yield item

    def disconnect(self):
        print(f"[FILE] 关闭文件流: {self.source.source_id}")

class EventDrivenMQConnector(BaseDataSourceConnector):
    def connect(self) -> bool:
        print(f"[MQ] 连接到消息队列: {self.source.source_id}")
        return True

    def extract(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        print(f"[MQ] 事件驱动接收消息: {query}")
        return [{"event_id": "e1", "type": "user_signup"}, 
                {"event_id": "e2", "type": "purchase"}]

    def extract_stream(self, query: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        for item in self.extract(query):
            yield item

    def disconnect(self):
        print(f"[MQ] 断开消息队列: {self.source.source_id}")

class DataValidator:
    def __init__(self):
        self.validation_rules: List[Callable] = []

    def add_rule(self, rule: Callable[[Any], bool]):
        self.validation_rules.append(rule)

    def validate(self, data: Any) -> tuple[bool, Optional[str]]:
        for rule in self.validation_rules:
            try:
                if not rule(data):
                    return False, f"Validation failed: {rule.__name__}"
            except Exception as e:
                return False, str(e)
        return True, None

class FormatStandardizer:
    def __init__(self):
        self.standard_formats: Dict[str, Callable] = {}

    def register_format(self, format_type: str, formatter: Callable):
        self.standard_formats[format_type] = formatter

    def standardize(self, data: Any, format_type: str = "default") -> Any:
        formatter = self.standard_formats.get(format_type)
        if formatter:
            return formatter(data)
        return self._default_standardize(data)

    def _default_standardize(self, data: Any) -> Any:
        if isinstance(data, str):
            return data.strip().lower()
        return data

class CacheOptimizer:
    def __init__(self, ttl: int = 3600):
        self.cache: Dict[str, tuple[Any, datetime]] = {}
        self.ttl = ttl

    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            value, timestamp = self.cache[key]
            if datetime.now() - timestamp < timedelta(seconds=self.ttl):
                return value
            else:
                del self.cache[key]
        return None

    def set(self, key: str, value: Any):
        self.cache[key] = (value, datetime.now())

class SmartPreprocessingLayer:
    def __init__(self, control_center: 'EnhancedETLControlCenter'):
        self.control_center = control_center
        self.validator = DataValidator()
        self.standardizer = FormatStandardizer()
        self.cache = CacheOptimizer()
        self.metrics = ETLMetrics()

    def preprocess(self, records: List[ETLRecord]) -> List[ETLRecord]:
        self.control_center.control_stage(ETLStage.PREPROCESS, "start")
        processed = []
        
        for record in records:
            try:
                cache_key = f"{record.source_id}_{json.dumps(record.data, sort_keys=True)}"
                cached = self.cache.get(cache_key)
                
                if cached is not None:
                    self.metrics.cache_hits += 1
                    processed.append(cached)
                    continue
                
                self.metrics.cache_misses += 1
                
                valid, error = self.validator.validate(record.data)
                if not valid:
                    record.error = error
                    record.quality_score = 0.3
                    processed.append(record)
                    continue
                
                standardized = self.standardizer.standardize(record.data)
                record.data = standardized
                record.quality_score = 0.9
                record.processed_stages.append(ETLStage.PREPROCESS)
                
                self.cache.set(cache_key, record)
                processed.append(record)
                
            except Exception as e:
                record.error = str(e)
                record.quality_score = 0.1
                processed.append(record)
        
        self.control_center.control_stage(ETLStage.PREPROCESS, "complete")
        return processed

class LightweightExtractor:
    def __init__(self, control_center: 'EnhancedETLControlCenter'):
        self.control_center = control_center
        self.sources: Dict[str, BaseDataSourceConnector] = {}

    def register_source(self, source: DataSource) -> BaseDataSourceConnector:
        connectors = {
            DataSourceType.RELATIONAL_DB: MCPRelationalDBConnector,
            DataSourceType.API_INTERFACE: AsyncAPIConnector,
            DataSourceType.FILE_LOG: FileLogConnector,
            DataSourceType.MESSAGE_QUEUE: EventDrivenMQConnector
        }
        
        connector_class = connectors.get(source.source_type)
        if not connector_class:
            raise ValueError(f"Unsupported source type: {source.source_type}")
        
        connector = connector_class(source)
        self.sources[source.source_id] = connector
        return connector

    def extract(self, source_id: str, query: Optional[str] = None) -> List[ETLRecord]:
        self.control_center.control_stage(ETLStage.EXTRACT, "start")
        connector = self.sources.get(source_id)
        if not connector:
            return []
        
        connector.connect()
        data = connector.extract(query)
        
        records = [
            ETLRecord(
                record_id=f"{source_id}_{i}_{datetime.now().isoformat()}",
                source_id=source_id,
                stage=ETLStage.EXTRACT,
                timestamp=datetime.now(),
                data=item,
                processed_stages=[ETLStage.EXTRACT]
            ) for i, item in enumerate(data)
        ]
        
        connector.disconnect()
        self.control_center.control_stage(ETLStage.EXTRACT, "complete")
        return records

class AIEnhancedTransformer:
    def __init__(self, control_center: 'EnhancedETLControlCenter'):
        self.control_center = control_center
        self.transformation_rules: List[Callable] = []
        self.ai_optimizer: Optional['AIOptimizationEngine'] = None

    def add_transformation(self, rule: Callable):
        self.transformation_rules.append(rule)

    def set_ai_optimizer(self, optimizer: 'AIOptimizationEngine'):
        self.ai_optimizer = optimizer

    def transform(self, records: List[ETLRecord]) -> List[ETLRecord]:
        self.control_center.control_stage(ETLStage.TRANSFORM, "start")
        transformed = []
        
        for record in records:
            try:
                data = record.data
                for rule in self.transformation_rules:
                    data = rule(data)
                
                if self.ai_optimizer:
                    data = self.ai_optimizer.optimize_transform(data)
                
                record.data = data
                record.stage = ETLStage.TRANSFORM
                record.processed_stages.append(ETLStage.TRANSFORM)
                transformed.append(record)
                
            except Exception as e:
                record.error = str(e)
                record.quality_score *= 0.5
                transformed.append(record)
        
        self.control_center.control_stage(ETLStage.TRANSFORM, "complete")
        return transformed

class KnowledgeGraphGenerator:
    def __init__(self, control_center: 'EnhancedETLControlCenter', knowledge_graph: Any):
        self.control_center = control_center
        self.kg = knowledge_graph
        self.enrichment_rules: List[Callable] = []
        self.ai_optimizer: Optional['AIOptimizationEngine'] = None

    def add_enrichment_rule(self, rule: Callable):
        self.enrichment_rules.append(rule)

    def set_ai_optimizer(self, optimizer: 'AIOptimizationEngine'):
        self.ai_optimizer = optimizer

    def generate(self, records: List[ETLRecord]) -> List[ETLRecord]:
        self.control_center.control_stage(ETLStage.ENRICH, "start")
        enriched = []
        
        for record in records:
            try:
                data = record.data
                for rule in self.enrichment_rules:
                    data = rule(data, self.kg)
                
                if self.ai_optimizer:
                    data = self.ai_optimizer.optimize_enrich(data)
                
                record.data = data
                record.stage = ETLStage.ENRICH
                record.processed_stages.append(ETLStage.ENRICH)
                enriched.append(record)
                
            except Exception as e:
                record.error = str(e)
                record.quality_score *= 0.5
                enriched.append(record)
        
        self.control_center.control_stage(ETLStage.ENRICH, "complete")
        return enriched

class EnhancedLoadLayer:
    def __init__(self, control_center: 'EnhancedETLControlCenter', knowledge_graph: Any):
        self.control_center = control_center
        self.kg = knowledge_graph
        self.load_targets: Dict[str, Callable] = {
            "lqm_db": self._load_to_lqm_db,
            "knowledge_graph": self._load_to_knowledge_graph,
            "vector_db": self._load_to_vector_db,
            "cache": self._load_to_cache
        }
        self.cache_store = {}

    def load(self, records: List[ETLRecord], targets: Optional[List[str]] = None) -> Dict[str, int]:
        self.control_center.control_stage(ETLStage.LOAD, "start")
        stats = {target: 0 for target in self.load_targets}
        stats["failed"] = 0
        
        load_targets = targets or list(self.load_targets.keys())
        
        for record in records:
            try:
                for target in load_targets:
                    if target in self.load_targets:
                        self.load_targets[target](record)
                        stats[target] += 1
                record.processed_stages.append(ETLStage.LOAD)
                
            except Exception as e:
                record.error = str(e)
                stats["failed"] += 1
        
        self.control_center.control_stage(ETLStage.LOAD, "complete")
        return stats

    def _load_to_lqm_db(self, record: ETLRecord):
        print(f"[LQM-DB] 加载记录: {record.record_id}")

    def _load_to_knowledge_graph(self, record: ETLRecord):
        print(f"[KG] 加载到知识图谱: {record.record_id}")

    def _load_to_vector_db(self, record: ETLRecord):
        print(f"[VECTOR] 加载到向量数据库: {record.record_id}")

    def _load_to_cache(self, record: ETLRecord):
        cache_key = f"{record.source_id}_{record.record_id}"
        self.cache_store[cache_key] = record.data
        print(f"[CACHE] 缓存记录: {record.record_id}")

class PerformanceMonitor:
    def __init__(self):
        self.performance_data: List[Dict[str, Any]] = []

    def record_stage(self, stage: ETLStage, latency_ms: float):
        self.performance_data.append({
            "stage": stage.value,
            "latency_ms": latency_ms,
            "timestamp": datetime.now().isoformat()
        })

    def get_average_latency(self, stage: Optional[ETLStage] = None) -> float:
        data = self.performance_data
        if stage:
            data = [d for d in data if d["stage"] == stage.value]
        if not data:
            return 0.0
        return sum(d["latency_ms"] for d in data) / len(data)

class DataQualityChecker:
    def __init__(self):
        self.quality_history: List[Dict[str, Any]] = []

    def check_quality(self, records: List[ETLRecord]) -> Dict[str, Any]:
        avg_quality = sum(r.quality_score for r in records) / len(records) if records else 0
        failed_count = sum(1 for r in records if r.error is not None)
        
        quality_report = {
            "average_score": avg_quality,
            "failed_count": failed_count,
            "total_count": len(records),
            "success_rate": 1 - failed_count / len(records) if records else 1
        }
        
        self.quality_history.append({
            **quality_report,
            "timestamp": datetime.now().isoformat()
        })
        
        return quality_report

class SmartAlerting:
    def __init__(self):
        self.alerts: List[Dict[str, Any]] = []
        self.alert_callbacks: List[Callable] = []

    def register_callback(self, callback: Callable):
        self.alert_callbacks.append(callback)

    def alert(self, level: str, message: str, context: Optional[Dict[str, Any]] = None):
        alert = {
            "level": level,
            "message": message,
            "context": context or {},
            "timestamp": datetime.now().isoformat()
        }
        self.alerts.append(alert)
        
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception:
                pass

class SelfHealingMechanism:
    def __init__(self, pipeline: 'EnhancedKnowledgeETLPipeline'):
        self.pipeline = pipeline
        self.healing_strategies: Dict[str, Callable] = {
            "high_error_rate": self._retry_with_batching,
            "low_quality": self._apply_data_cleansing,
            "high_latency": self._adjust_parallelism
        }

    def attempt_heal(self, issue: str, metrics: ETLMetrics) -> bool:
        strategy = self.healing_strategies.get(issue)
        if strategy:
            return strategy(metrics)
        return False

    def _retry_with_batching(self, metrics: ETLMetrics) -> bool:
        print("[HEAL] 重试批量处理")
        metrics.records_healed += 1
        return True

    def _apply_data_cleansing(self, metrics: ETLMetrics) -> bool:
        print("[HEAL] 应用数据清洗")
        metrics.records_healed += 1
        return True

    def _adjust_parallelism(self, metrics: ETLMetrics) -> bool:
        print("[HEAL] 调整并行度")
        metrics.records_healed += 1
        return True

class EnhancedETLControlCenter:
    def __init__(self):
        self.pipeline_status = PipelineStatus.IDLE
        self.current_stage: Optional[ETLStage] = None
        self.listeners: List[Callable] = []
        self.stage_hooks: Dict[ETLStage, List[Callable]] = {stage: [] for stage in ETLStage}
        self.start_times: Dict[ETLStage, datetime] = {}

    def register_listener(self, listener: Callable):
        self.listeners.append(listener)

    def register_stage_hook(self, stage: ETLStage, hook: Callable):
        self.stage_hooks[stage].append(hook)

    def notify_listeners(self, event: Dict[str, Any]):
        for listener in self.listeners:
            try:
                listener(event)
            except Exception:
                pass

    def control_stage(self, stage: ETLStage, action: str):
        self.current_stage = stage
        
        if action == "start":
            self.start_times[stage] = datetime.now()
        
        for hook in self.stage_hooks.get(stage, []):
            try:
                hook(action)
            except Exception:
                pass
        
        self.notify_listeners({
            "stage": stage.value,
            "action": action,
            "timestamp": datetime.now().isoformat()
        })

    def get_status(self) -> Dict[str, Any]:
        return {
            "pipeline_status": self.pipeline_status.value,
            "current_stage": self.current_stage.value if self.current_stage else None,
            "listeners_count": len(self.listeners)
        }

class AIOptimizationEngine:
    def __init__(self):
        self.optimization_rules: Dict[str, List[Callable]] = {
            "transform": [],
            "enrich": []
        }

    def optimize_transform(self, data: Any) -> Any:
        for rule in self.optimization_rules.get("transform", []):
            data = rule(data)
        return data

    def optimize_enrich(self, data: Any) -> Any:
        for rule in self.optimization_rules.get("enrich", []):
            data = rule(data)
        return data

    def add_optimization_rule(self, stage: str, rule: Callable):
        if stage not in self.optimization_rules:
            self.optimization_rules[stage] = []
        self.optimization_rules[stage].append(rule)

class EnhancedKnowledgeETLPipeline:
    def __init__(self, knowledge_graph: Any):
        self.kg = knowledge_graph
        self.control_center = EnhancedETLControlCenter()
        self.preprocessing_layer = SmartPreprocessingLayer(self.control_center)
        self.extractor = LightweightExtractor(self.control_center)
        self.transformer = AIEnhancedTransformer(self.control_center)
        self.kg_generator = KnowledgeGraphGenerator(self.control_center, knowledge_graph)
        self.load_layer = EnhancedLoadLayer(self.control_center, knowledge_graph)
        self.ai_optimizer = AIOptimizationEngine()
        
        self.performance_monitor = PerformanceMonitor()
        self.data_quality_checker = DataQualityChecker()
        self.smart_alerting = SmartAlerting()
        self.self_healing = SelfHealingMechanism(self)
        
        self.metrics = ETLMetrics()

        self.transformer.set_ai_optimizer(self.ai_optimizer)
        self.kg_generator.set_ai_optimizer(self.ai_optimizer)
        
        self.control_center.register_listener(self._on_control_event)

    def _on_control_event(self, event: Dict[str, Any]):
        if event.get("action") == "error":
            self.smart_alerting.alert(
                "error",
                f"Pipeline error at stage {event.get('stage')}",
                event
            )

    def add_data_source(self, source: DataSource):
        self.extractor.register_source(source)

    def run(self, source_id: Optional[str] = None, 
            load_targets: Optional[List[str]] = None) -> Dict[str, Any]:
        
        self.control_center.pipeline_status = PipelineStatus.RUNNING
        start_time = datetime.now()
        
        if source_id:
            records = self.extractor.extract(source_id)
        else:
            records = []
            for src_id in self.extractor.sources:
                records.extend(self.extractor.extract(src_id))
        
        self.metrics.records_processed = len(records)
        
        preprocessed = self.preprocessing_layer.preprocess(records)
        transformed = self.transformer.transform(preprocessed)
        enriched = self.kg_generator.generate(transformed)
        load_stats = self.load_layer.load(enriched, load_targets)
        
        quality_report = self.data_quality_checker.check_quality(enriched)
        
        total_latency = (datetime.now() - start_time).total_seconds() * 1000
        self.metrics.stage_latencies["total"] = total_latency
        
        self.control_center.pipeline_status = PipelineStatus.IDLE
        
        return {
            "status": "completed",
            "records_processed": self.metrics.records_processed,
            "load_stats": load_stats,
            "quality_report": quality_report,
            "alerts": self.smart_alerting.alerts[-5:],
            "metrics": {
                "records_processed": self.metrics.records_processed,
                "records_failed": self.metrics.records_failed,
                "records_healed": self.metrics.records_healed,
                "total_latency_ms": total_latency,
                "cache_hits": self.preprocessing_layer.metrics.cache_hits,
                "cache_misses": self.preprocessing_layer.metrics.cache_misses
            }
        }

    def get_pipeline_status(self) -> Dict[str, Any]:
        return {
            "control_center": self.control_center.get_status(),
            "ai_optimizer_active": len(self.ai_optimizer.optimization_rules) > 0,
            "monitored_alerts": len(self.smart_alerting.alerts),
            "average_latency_ms": self.performance_monitor.get_average_latency()
        }
