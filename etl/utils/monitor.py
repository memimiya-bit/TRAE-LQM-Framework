"""ETL管道监控器"""
from datetime import datetime
from typing import Dict, Any, List

class PipelineMonitor:
    """管道监控器"""
    
    def __init__(self):
        self.metrics_history = []
    
    def record_metrics(self, pipeline_metrics: Dict[str, Any]):
        """记录指标"""
        self.metrics_history.append({
            'timestamp': datetime.now().isoformat(),
            **pipeline_metrics
        })
    
    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        if not self.metrics_history:
            return {}
        
        recent_metrics = self.metrics_history[-10:]
        
        return {
            'avg_duration': sum(m.get('duration_seconds', 0) for m in recent_metrics) / len(recent_metrics),
            'avg_throughput': sum(m.get('throughput', 0) for m in recent_metrics) / len(recent_metrics),
            'avg_success_rate': sum(m.get('success_rate', 0) for m in recent_metrics) / len(recent_metrics),
            'total_processed': sum(m.get('loaded', 0) for m in recent_metrics),
            'total_failed': sum(m.get('failed', 0) for m in recent_metrics),
            'execution_count': len(recent_metrics)
        }
    
    def alert_on_anomalies(self, threshold: Dict[str, float] = None) -> List[str]:
        """异常告警"""
        alerts = []
        default_threshold = {
            'success_rate': 95.0,
            'max_duration': 300.0,
            'min_throughput': 1.0
        }
        
        effective_threshold = {**default_threshold, **(threshold or {})}
        latest = self.metrics_history[-1] if self.metrics_history else None
        
        if latest:
            if latest.get('success_rate', 100) < effective_threshold['success_rate']:
                alerts.append(f"Low success rate: {latest['success_rate']:.2f}%")
            
            if latest.get('duration_seconds', 0) > effective_threshold['max_duration']:
                alerts.append(f"High duration: {latest['duration_seconds']:.2f}s")
            
            if latest.get('throughput', float('inf')) < effective_threshold['min_throughput']:
                alerts.append(f"Low throughput: {latest['throughput']:.2f} records/s")
        
        return alerts
    
    def get_historical_trend(self, window_size: int = 24) -> Dict[str, Any]:
        """获取历史趋势"""
        if not self.metrics_history:
            return {}
        
        recent = self.metrics_history[-window_size:]
        
        return {
            'timestamps': [m['timestamp'] for m in recent],
            'durations': [m.get('duration_seconds', 0) for m in recent],
            'throughputs': [m.get('throughput', 0) for m in recent],
            'success_rates': [m.get('success_rate', 0) for m in recent]
        }
    
    def reset(self):
        """重置监控数据"""
        self.metrics_history = []

# 创建全局监控实例
pipeline_monitor = PipelineMonitor()
