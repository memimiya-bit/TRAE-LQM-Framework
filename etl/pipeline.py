"""ETL管道核心模块"""
import time
from typing import Dict, Any, List, Type
from .extractors.base_extractor import DataExtractor
from .extractors.database_extractor import DatabaseExtractor
from .extractors.file_extractor import FileExtractor
from .extractors.api_extractor import APIExtractor
from .transformers.base_transformer import BaseTransformer, DataTransformer
from .transformers.data_cleaner import DataCleaner
from .transformers.field_mapper import FieldMapper
from .transformers.knowledge_graph_transformer import KnowledgeGraphTransformer
from .loaders.base_loader import DataLoader
from .loaders.lqm_database_loader import LQMDatabaseLoader
from .loaders.knowledge_graph_loader import KnowledgeGraphLoader
from .loaders.vector_database_loader import VectorDatabaseLoader
from .utils.logger import etl_logger
from .utils.metrics import ETLMetrics


class ETLPipeline:
    """ETL管道主类"""
    
    EXTRACTOR_MAP: Dict[str, Type[DataExtractor]] = {
        'database': DatabaseExtractor,
        'file': FileExtractor,
        'api': APIExtractor
    }
    
    TRANSFORMER_MAP: Dict[str, Type[BaseTransformer]] = {
        'data_cleaner': DataCleaner,
        'field_mapper': FieldMapper,
        'data_transformer': DataTransformer,
        'knowledge_graph': KnowledgeGraphTransformer
    }
    
    LOADER_MAP: Dict[str, Type[DataLoader]] = {
        'database': LQMDatabaseLoader,
        'knowledge_graph': KnowledgeGraphLoader,
        'vector': VectorDatabaseLoader
    }
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.extractor = None
        self.transformers = []
        self.loader = None
        self.metrics = ETLMetrics()
        
        self._initialize_components()
    
    def _initialize_components(self):
        """初始化ETL组件"""
        extractor_type = self.config.get('extractor', 'database')
        extractor_config = self.config.get('extractor_config', {})
        if extractor_type in self.EXTRACTOR_MAP:
            self.extractor = self.EXTRACTOR_MAP[extractor_type](extractor_config)
        
        transformer_configs = self.config.get('transformers', [])
        for t_config in transformer_configs:
            t_type = t_config.get('type', 'data_cleaner')
            if t_type in self.TRANSFORMER_MAP:
                self.transformers.append(self.TRANSFORMER_MAP[t_type](t_config))
        
        loader_type = self.config.get('loader', 'database')
        loader_config = self.config.get('loader_config', {})
        if loader_type in self.LOADER_MAP:
            self.loader = self.LOADER_MAP[loader_type](loader_config)
    
    def extract(self) -> List[Dict[str, Any]]:
        """提取数据"""
        if not self.extractor:
            etl_logger.error("Extractor not initialized")
            return []
        
        etl_logger.log_extract_start(type(self.extractor).__name__)
        start_time = time.time()
        
        try:
            data = []
            result = self.extractor.extract()
            
            if hasattr(result, '__iter__') and not isinstance(result, list):
                for batch in result:
                    data.extend(batch)
            else:
                data = result
            
            duration = time.time() - start_time
            etl_logger.log_extract_end(len(data))
            self.metrics.record_extract(duration, len(data))
            return data
        except Exception as e:
            etl_logger.log_error('extract', e)
            self.metrics.record_error('extract', str(e))
            return []
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """转换数据"""
        if not self.transformers:
            return data
        
        start_time = time.time()
        
        try:
            transformed_data = data
            for transformer in self.transformers:
                etl_logger.log_transform_start(type(transformer).__name__)
                transformed_data = transformer.transform(transformed_data)
                etl_logger.log_transform_end(len(transformed_data))
            
            duration = time.time() - start_time
            self.metrics.record_transform(duration, len(transformed_data))
            return transformed_data
        except Exception as e:
            etl_logger.log_error('transform', e)
            self.metrics.record_error('transform', str(e))
            return []
    
    def load(self, data: List[Dict[str, Any]]) -> int:
        """加载数据"""
        if not self.loader:
            etl_logger.error("Loader not initialized")
            return 0
        
        etl_logger.log_load_start(type(self.loader).__name__)
        start_time = time.time()
        
        try:
            success = self.loader.load(data)
            duration = time.time() - start_time
            loaded = len(data) if success else 0
            etl_logger.log_load_end(loaded)
            self.metrics.record_load(duration, loaded)
            return loaded
        except Exception as e:
            etl_logger.log_error('load', e)
            self.metrics.record_error('load', str(e))
            return 0
    
    def run(self) -> ETLMetrics:
        """运行完整的ETL管道"""
        pipeline_name = self.config.get('name', 'default')
        etl_logger.log_pipeline_start(pipeline_name)
        self.metrics.start_pipeline()
        
        try:
            extracted_data = self.extract()
            
            if not extracted_data:
                etl_logger.warning("No data extracted, pipeline aborted")
                self.metrics.end_pipeline()
                etl_logger.log_pipeline_end(pipeline_name, 0, self.metrics.get_total_duration())
                return self.metrics
            
            transformed_data = self.transform(extracted_data)
            
            if not transformed_data:
                etl_logger.warning("No data after transformation, pipeline aborted")
                self.metrics.end_pipeline()
                etl_logger.log_pipeline_end(pipeline_name, 0, self.metrics.get_total_duration())
                return self.metrics
            
            loaded_count = self.load(transformed_data)
            
            self.metrics.end_pipeline()
            etl_logger.log_pipeline_end(pipeline_name, loaded_count, self.metrics.get_total_duration())
            
            return self.metrics
        
        except Exception as e:
            etl_logger.log_error('pipeline', e)
            self.metrics.record_error('pipeline', str(e))
            self.metrics.end_pipeline()
            return self.metrics


class AsyncETLPipeline(ETLPipeline):
    """异步ETL管道"""
    
    async def extract(self) -> List[Dict[str, Any]]:
        """异步提取数据"""
        if not self.extractor:
            etl_logger.error("Extractor not initialized")
            return []
        
        etl_logger.log_extract_start(type(self.extractor).__name__)
        start_time = time.time()
        
        try:
            if hasattr(self.extractor, 'extract') and callable(self.extractor.extract):
                result = self.extractor.extract()
                
                if hasattr(result, '__await__'):
                    result = await result
                
                data = []
                if hasattr(result, '__iter__') and not isinstance(result, list):
                    for batch in result:
                        data.extend(batch)
                else:
                    data = result
            
            duration = time.time() - start_time
            etl_logger.log_extract_end(len(data))
            self.metrics.record_extract(duration, len(data))
            return data
        except Exception as e:
            etl_logger.log_error('extract', e)
            self.metrics.record_error('extract', str(e))
            return []
    
    async def run(self) -> ETLMetrics:
        """异步运行完整的ETL管道"""
        pipeline_name = self.config.get('name', 'default')
        etl_logger.log_pipeline_start(pipeline_name)
        self.metrics.start_pipeline()
        
        try:
            extracted_data = await self.extract()
            
            if not extracted_data:
                etl_logger.warning("No data extracted, pipeline aborted")
                self.metrics.end_pipeline()
                etl_logger.log_pipeline_end(pipeline_name, 0, self.metrics.get_total_duration())
                return self.metrics
            
            transformed_data = self.transform(extracted_data)
            
            if not transformed_data:
                etl_logger.warning("No data after transformation, pipeline aborted")
                self.metrics.end_pipeline()
                etl_logger.log_pipeline_end(pipeline_name, 0, self.metrics.get_total_duration())
                return self.metrics
            
            loaded_count = self.load(transformed_data)
            
            self.metrics.end_pipeline()
            etl_logger.log_pipeline_end(pipeline_name, loaded_count, self.metrics.get_total_duration())
            
            return self.metrics
        
        except Exception as e:
            etl_logger.log_error('pipeline', e)
            self.metrics.record_error('pipeline', str(e))
            self.metrics.end_pipeline()
            return self.metrics