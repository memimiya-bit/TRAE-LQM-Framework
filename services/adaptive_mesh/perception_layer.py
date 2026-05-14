"""自适应服务网格 - LQM感知层"""
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import json
import time

class ServiceStatus(Enum):
    """服务状态枚举"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class ServiceInstance:
    """服务实例信息"""
    service_id: str
    instance_id: str
    host: str
    port: int
    status: ServiceStatus = ServiceStatus.UNKNOWN
    latency: float = 0.0
    error_rate: float = 0.0
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    last_updated: float = field(default_factory=lambda: time.time())

@dataclass
class TrafficMetrics:
    """流量指标"""
    request_count: int = 0
    success_rate: float = 1.0
    avg_latency: float = 0.0
    p95_latency: float = 0.0
    p99_latency: float = 0.0
    error_count: int = 0

@dataclass
class RouteRule:
    """路由规则"""
    rule_id: str
    service_id: str
    conditions: Dict[str, Any]
    actions: Dict[str, Any]
    priority: int = 1
    enabled: bool = True

class PerceptionLayer:
    """LQM感知层 - 服务状态感知与指标收集"""
    
    def __init__(self):
        self.services: Dict[str, List[ServiceInstance]] = {}
        self.metrics: Dict[str, TrafficMetrics] = {}
    
    def register_service(self, service_id: str, instances: List[ServiceInstance]):
        """注册服务实例"""
        self.services[service_id] = instances
    
    def update_instance_status(self, service_id: str, instance_id: str, status: ServiceStatus):
        """更新实例状态"""
        if service_id in self.services:
            for instance in self.services[service_id]:
                if instance.instance_id == instance_id:
                    instance.status = status
                    instance.last_updated = time.time()
    
    def update_metrics(self, service_id: str, metrics: TrafficMetrics):
        """更新服务指标"""
        self.metrics[service_id] = metrics
    
    def get_healthy_instances(self, service_id: str) -> List[ServiceInstance]:
        """获取健康的服务实例"""
        if service_id not in self.services:
            return []
        return [inst for inst in self.services[service_id] 
                if inst.status == ServiceStatus.HEALTHY]
    
    def get_service_status(self, service_id: str) -> ServiceStatus:
        """获取服务整体状态"""
        if service_id not in self.services:
            return ServiceStatus.UNKNOWN
        
        instances = self.services[service_id]
        healthy_count = sum(1 for inst in instances if inst.status == ServiceStatus.HEALTHY)
        degraded_count = sum(1 for inst in instances if inst.status == ServiceStatus.DEGRADED)
        
        if healthy_count == len(instances):
            return ServiceStatus.HEALTHY
        elif healthy_count > 0:
            return ServiceStatus.DEGRADED
        else:
            return ServiceStatus.UNHEALTHY
