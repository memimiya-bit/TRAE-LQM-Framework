"""容错ETL管道"""
from datetime import datetime
from typing import Dict, Any, List, Callable, Optional
import asyncio
import logging

from .pipeline import ETLPipeline
from .utils.retry import retry_on_failure
from .utils.monitor import pipeline_monitor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FaultTolerantPipeline(ETLPipeline):
    """容错ETL管道"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.retry_config = {
            'max_retries': config.get('max_retries', 3),
            'delay': config.get('retry_delay', 2.0)
        }
        self.fallback_handler = config.get('fallback_handler')
    
    @retry_on_failure(max_retries=3, delay=2.0)
    def run_with_retry(self) -> Dict[str, Any]:
        """带重试的运行"""
        return self.run()
    
    def run_with_fallback(self) -> Dict[str, Any]:
        """带降级的运行"""
        try:
            return self.run_with_retry()
        except Exception as e:
            logger.error(f"Pipeline failed with retries, executing fallback: {e}")
            
            if self.fallback_handler:
                try:
                    return self.fallback_handler()
                except Exception as fallback_e:
                    logger.error(f"Fallback also failed: {fallback_e}")
            
            return {
                'success': False,
                'error': str(e),
                'metrics': self.metrics.to_dict()
            }
    
    def run_with_monitoring(self) -> Dict[str, Any]:
        """带监控的运行"""
        metrics = self.run_with_retry()
        pipeline_monitor.record_metrics(metrics)
        
        alerts = pipeline_monitor.alert_on_anomalies()
        if alerts:
            logger.warning(f"Anomalies detected: {', '.join(alerts)}")
        
        return metrics


class DataTransformer:
    """数据转换器"""
    
    def __init__(self):
        self.transformations = []
    
    def add_transformation(self, transform: Callable):
        """添加转换函数"""
        self.transformations.append(transform)
    
    def transform(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """应用所有转换"""
        result = data
        for transform in self.transformations:
            result = transform(result)
        return result
    
    def clean_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清洗数据"""
        cleaned = []
        for record in data:
            cleaned_record = {k: v.strip() if isinstance(v, str) else v for k, v in record.items()}
            cleaned_record = {k: v for k, v in cleaned_record.items() if v not in ['', None]}
            cleaned.append(cleaned_record)
        return cleaned
    
    def normalize_text(self, data: List[Dict[str, Any]], fields: List[str]) -> List[Dict[str, Any]]:
        """标准化文本字段"""
        for record in data:
            for field in fields:
                if field in record and isinstance(record[field], str):
                    record[field] = record[field].strip().lower()
        return data


class LQMETLPipeline:
    """LQM微服务框架ETL管道（高级API）"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.extractor = None
        self.transformer = None
        self.loader = None
        self.metrics = {
            'extracted': 0,
            'transformed': 0,
            'loaded': 0,
            'failed': 0,
            'start_time': None,
            'end_time': None
        }
    
    def configure_extractor(self, extractor_type: str, **kwargs):
        """配置提取器"""
        from .extractors.database_extractor import DatabaseExtractor
        from .extractors.api_extractor import APIExtractor
        from .extractors.file_extractor import FileExtractor
        
        if extractor_type == 'database':
            self.extractor = DatabaseExtractor(kwargs)
        elif extractor_type == 'api':
            self.extractor = APIExtractor(kwargs)
        elif extractor_type == 'file':
            self.extractor = FileExtractor(kwargs)
        else:
            raise ValueError(f"Unknown extractor type: {extractor_type}")
    
    def configure_transformer(self, transformations: List[Callable]):
        """配置转换器"""
        self.transformer = DataTransformer()
        for transform in transformations:
            self.transformer.add_transformation(transform)
    
    def configure_loader(self, loader_type: str, **kwargs):
        """配置加载器"""
        from .loaders.lqm_database_loader import LQMDatabaseLoader
        from .loaders.knowledge_graph_loader import KnowledgeGraphLoader
        
        if loader_type == 'lqm_db':
            self.loader = LQMDatabaseLoader(kwargs)
        elif loader_type == 'knowledge_graph':
            self.loader = KnowledgeGraphLoader(kwargs)
        elif loader_type == 'file':
            from .loaders.file_loader import FileLoader
            self.loader = FileLoader(kwargs)
        else:
            raise ValueError(f"Unknown loader type: {loader_type}")
    
    def run(self) -> Dict[str, Any]:
        """运行ETL管道"""
        self.metrics['start_time'] = datetime.now()
        
        try:
            logger.info("Starting extraction...")
            extracted_data = []
            
            if hasattr(self.extractor, 'extract') and callable(self.extractor.extract):
                result = self.extractor.extract()
                if hasattr(result, '__aiter__') or hasattr(result, '__await__'):
                    extracted_data = asyncio.run(result)
                elif isinstance(result, list):
                    extracted_data = result
                elif hasattr(result, '__iter__'):
                    for batch in result:
                        extracted_data.extend(batch)
            
            self.metrics['extracted'] = len(extracted_data)
            logger.info(f"Extracted {len(extracted_data)} records")
            
            valid_data = extracted_data
            if hasattr(self.extractor, 'validate') and callable(self.extractor.validate):
                valid_data = self.extractor.validate(extracted_data)
            
            self.metrics['failed'] += len(extracted_data) - len(valid_data)
            
            if not valid_data:
                raise ValueError("No valid data after validation")
            
            logger.info("Starting transformation...")
            if self.transformer:
                transformed_data = self.transformer.transform(valid_data)
            else:
                transformed_data = valid_data
            
            self.metrics['transformed'] = len(transformed_data)
            logger.info(f"Transformed {len(transformed_data)} records")
            
            logger.info("Starting loading...")
            if hasattr(self.loader, 'load') and callable(self.loader.load):
                loaded_count = self.loader.load(transformed_data)
                self.metrics['loaded'] = loaded_count
                logger.info(f"Loaded {loaded_count} records successfully")
            
            self.metrics['end_time'] = datetime.now()
            logger.info("ETL pipeline completed")
            
            return self.get_metrics()
            
        except Exception as e:
            logger.error(f"ETL pipeline failed: {e}")
            self.metrics['end_time'] = datetime.now()
            raise
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取管道指标"""
        duration = (self.metrics['end_time'] - self.metrics['start_time']).total_seconds()
        
        return {
            **self.metrics,
            'duration_seconds': duration,
            'throughput': self.metrics['loaded'] / duration if duration > 0 else 0,
            'success_rate': (self.metrics['loaded'] / self.metrics['extracted'] * 100)
                           if self.metrics['extracted'] > 0 else 0
        }
    
    def close(self):
        """关闭资源"""
        if hasattr(self.loader, 'close') and callable(self.loader.close):
            self.loader.close()
