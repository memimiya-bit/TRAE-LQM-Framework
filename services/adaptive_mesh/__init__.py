"""自适应服务网格主模块"""
from typing import Dict, Any, Optional, List
from .perception_layer import PerceptionLayer, ServiceInstance, ServiceStatus, TrafficMetrics
from .decision_engine import TrafficDecisionEngine, CircuitBreakerConfig
from .execution_layer import ExecutionLayer, ServiceContract, SLAConfig, RetryConfig, RetryStrategy
import time

class AdaptiveServiceMesh:
    """自适应服务网格 - 整合感知、决策、执行三层"""
    
    def __init__(self):
        self.perception = PerceptionLayer()
        self.decision_engine = TrafficDecisionEngine()
        self.execution = ExecutionLayer()
    
    def init_service(self, service_id: str, instances: List[ServiceInstance], 
                     sla_config: Optional[SLAConfig] = None,
                     cb_config: Optional[CircuitBreakerConfig] = None):
        """初始化服务"""
        self.perception.register_service(service_id, instances)
        self.decision_engine.init_circuit_breaker(service_id, cb_config)
        
        contract = ServiceContract(
            service_id=service_id,
            sla=sla_config or SLAConfig(),
            retry_config=RetryConfig(strategy=RetryStrategy.EXPONENTIAL_BACKOFF)
        )
        self.execution.register_contract(contract)
    
    def update_service_metrics(self, service_id: str, metrics: Dict[str, Any]):
        """更新服务指标"""
        traffic_metrics = TrafficMetrics(
            request_count=metrics.get("request_count", 0),
            success_rate=metrics.get("success_rate", 1.0),
            avg_latency=metrics.get("avg_latency", 0.0),
            p95_latency=metrics.get("p95_latency", 0.0),
            p99_latency=metrics.get("p99_latency", 0.0),
            error_count=metrics.get("error_count", 0)
        )
        self.perception.update_metrics(service_id, traffic_metrics)
        
        # 更新熔断器状态
        success = metrics.get("success_rate", 1.0) > 0.9
        self.decision_engine.update_circuit_breaker(service_id, success)
    
    def update_instance_health(self, service_id: str, instance_id: str, health_data: Dict[str, Any]):
        """更新实例健康状态"""
        status = ServiceStatus.HEALTHY
        if health_data.get("error_rate", 0) > 0.2 or health_data.get("latency", 0) > 2000:
            status = ServiceStatus.DEGRADED
        if health_data.get("error_rate", 0) > 0.5 or not health_data.get("healthy", True):
            status = ServiceStatus.UNHEALTHY
        
        self.perception.update_instance_status(service_id, instance_id, status)
        
        # 更新实例指标
        if service_id in self.perception.services:
            for inst in self.perception.services[service_id]:
                if inst.instance_id == instance_id:
                    inst.latency = health_data.get("latency", 0)
                    inst.error_rate = health_data.get("error_rate", 0)
                    inst.cpu_usage = health_data.get("cpu_usage", 0)
                    inst.memory_usage = health_data.get("memory_usage", 0)
    
    def route_request(self, service_id: str, request_context: Dict[str, Any]) -> Dict[str, Any]:
        """路由请求"""
        # 检查熔断器
        if self.decision_engine.is_circuit_open(service_id):
            return {"status": "circuit_open", "message": "Service circuit is open"}
        
        # 获取健康实例
        instances = self.perception.get_healthy_instances(service_id)
        if not instances:
            return {"status": "no_instances", "message": "No healthy instances available"}
        
        # 评估路由规则
        rule_actions = self.decision_engine.evaluate_rules(request_context)
        if rule_actions:
            target_instance_id = rule_actions.get("target_instance")
            if target_instance_id:
                target_inst = next((inst for inst in instances 
                                  if inst.instance_id == target_instance_id), None)
                if target_inst:
                    return self._execute_request(service_id, request_context, target_inst)
        
        # 使用负载均衡选择实例
        selected_instance = self.decision_engine.select_instance(service_id, instances)
        if not selected_instance:
            return {"status": "error", "message": "Failed to select instance"}
        
        return self._execute_request(service_id, request_context, selected_instance)
    
    def _execute_request(self, service_id: str, request_data: Dict[str, Any], instance: ServiceInstance) -> Dict[str, Any]:
        """执行请求"""
        result = self.execution.execute_request(service_id, request_data, instance)
        
        # 更新熔断器状态
        success = result.get("status") == "success"
        self.decision_engine.update_circuit_breaker(service_id, success)
        
        return result
    
    def update_knowledge_context(self, service_id: str, knowledge_context: Dict[str, Any]):
        """更新知识上下文"""
        self.execution.update_sla_based_on_knowledge(service_id, knowledge_context)
    
    def get_service_status_summary(self, service_id: Optional[str] = None) -> Dict[str, Any]:
        """获取服务状态摘要"""
        if service_id:
            return self._get_single_service_status(service_id)
        
        summary = {}
        for service_id in self.perception.services:
            summary[service_id] = self._get_single_service_status(service_id)
        
        return summary
    
    def _get_single_service_status(self, service_id: str) -> Dict[str, Any]:
        """获取单个服务状态"""
        status = self.perception.get_service_status(service_id)
        circuit_state = self.decision_engine.circuit_breakers.get(service_id, {}).state.value if service_id in self.decision_engine.circuit_breakers else "unknown"
        metrics = self.perception.metrics.get(service_id, None)
        
        return {
            "service_id": service_id,
            "status": status.value,
            "circuit_state": circuit_state,
            "instances": len(self.perception.services.get(service_id, [])),
            "metrics": {
                "request_count": metrics.request_count if metrics else 0,
                "success_rate": metrics.success_rate if metrics else 1.0,
                "avg_latency": metrics.avg_latency if metrics else 0.0
            } if metrics else None
        }
    
    def predict_failure(self, service_id: str, prediction_window: int = 60) -> Dict[str, Any]:
        """预测服务失败风险"""
        metrics = self.perception.metrics.get(service_id)
        if not metrics:
            return {"risk_level": "unknown", "confidence": 0.0}
        
        risk_score = 0.0
        
        # 基于历史错误率预测
        if metrics.error_rate > 0.1:
            risk_score += 0.3
        
        # 基于延迟趋势预测
        if metrics.avg_latency > 500:
            risk_score += 0.2
        
        # 基于熔断器状态
        cb = self.decision_engine.circuit_breakers.get(service_id)
        if cb and cb.state.value == "half_open":
            risk_score += 0.3
        
        # 基于实例健康度
        healthy_count = len(self.perception.get_healthy_instances(service_id))
        total_count = len(self.perception.services.get(service_id, []))
        if total_count > 0 and healthy_count / total_count < 0.5:
            risk_score += 0.2
        
        risk_level = "low"
        if risk_score > 0.7:
            risk_level = "high"
        elif risk_score > 0.4:
            risk_level = "medium"
        
        return {
            "risk_level": risk_level,
            "confidence": min(risk_score, 1.0),
            "factors": {
                "error_rate": metrics.error_rate if metrics else 0,
                "avg_latency": metrics.avg_latency if metrics else 0,
                "healthy_ratio": healthy_count / total_count if total_count > 0 else 0
            }
        }
