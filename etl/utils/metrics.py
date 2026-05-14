"""ETL指标收集工具"""
from datetime import datetime
from typing import Dict, Any

class ETLMetrics:
    """ETL指标收集器"""
    
    def __init__(self):
        self.metrics = {
            'pipeline_start_time': None,
            'pipeline_end_time': None,
            'extract_duration': 0,
            'transform_duration': 0,
            'load_duration': 0,
            'records_extracted': 0,
            'records_transformed': 0,
            'records_loaded': 0,
            'errors': []
        }
    
    def start_pipeline(self):
        """记录管道开始时间"""
        self.metrics['pipeline_start_time'] = datetime.now()
    
    def end_pipeline(self):
        """记录管道结束时间"""
        self.metrics['pipeline_end_time'] = datetime.now()
    
    def record_extract(self, duration: float, record_count: int):
        """记录提取指标"""
        self.metrics['extract_duration'] = duration
        self.metrics['records_extracted'] = record_count
    
    def record_transform(self, duration: float, record_count: int):
        """记录转换指标"""
        self.metrics['transform_duration'] = duration
        self.metrics['records_transformed'] = record_count
    
    def record_load(self, duration: float, record_count: int):
        """记录加载指标"""
        self.metrics['load_duration'] = duration
        self.metrics['records_loaded'] = record_count
    
    def record_error(self, stage: str, error: str):
        """记录错误"""
        self.metrics['errors'].append({
            'stage': stage,
            'error': error,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_total_duration(self) -> float:
        """获取总耗时"""
        if self.metrics['pipeline_start_time'] and self.metrics['pipeline_end_time']:
            return (self.metrics['pipeline_end_time'] - self.metrics['pipeline_start_time']).total_seconds()
        return 0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'total_duration': self.get_total_duration(),
            **self.metrics
        }
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"""ETL Metrics:
  Pipeline Duration: {self.get_total_duration():.2f}s
  Extract: {self.metrics['records_extracted']} records in {self.metrics['extract_duration']:.2f}s
  Transform: {self.metrics['records_transformed']} records in {self.metrics['transform_duration']:.2f}s
  Load: {self.metrics['records_loaded']} records in {self.metrics['load_duration']:.2f}s
  Errors: {len(self.metrics['errors'])}"""
