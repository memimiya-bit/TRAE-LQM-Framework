"""自适应服务网格执行层"""
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from enum import Enum
import json

class RetryStrategy(Enum):
    """重试策略"""
    NO_RETRY = "no_retry"
    IMMEDIATE = "immediate"
    EXPONENTIAL_BACKOFF = "exponential_backoff"
    FIXED_DELAY = "fixed_delay"
    JITTERED = "jittered"

@dataclass
class RetryConfig:
    """重试配置"""
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF
    max_attempts: int = 3
    initial_delay_ms: int = 100
    max_delay_ms: int = 10000
    backoff_factor: float = 2.0

@dataclass
class SLAConfig:
    """服务质量配置"""
    latency_threshold_ms: int = 1000
    error_rate_threshold: float = 0.05
    availability_target: float = 0.999
    throughput_min: int = 100

@dataclass
class ServiceContract:
    """服务契约"""
    service_id: str
    sla: SLAConfig
    retry_config: RetryConfig
    enabled: bool = True

class ExecutionLayer:
    """执行层 - 服务网格执行引擎"""
    
    def __init__(self):
        self.service_contracts: Dict[str, ServiceContract] = {}
        self.retry_strategies: Dict[RetryStrategy, Callable] = {
            RetryStrategy.IMMEDIATE: self._retry_immediate,
            RetryStrategy.EXPONENTIAL_BACKOFF: self._retry_exponential,
            RetryStrategy.FIXED_DELAY: self._retry_fixed,
            RetryStrategy.JITTERED: self._retry_jittered
        }
    
    def register_contract(self, contract: ServiceContract):
        """注册服务契约"""
        self.service_contracts[contract.service_id] = contract
    
    def get_contract(self, service_id: str) -> Optional[ServiceContract]:
        """获取服务契约"""
        return self.service_contracts.get(service_id)
    
    def execute_request(self, service_id: str, request_data: Dict[str, Any], 
                        instance: Any) -> Dict[str, Any]:
        """执行请求"""
        contract = self.get_contract(service_id)
        
        if not contract or not contract.enabled:
            return {"status": "error", "message": "Service contract not found"}
        
        attempts = 0
        last_error = None
        
        while attempts < contract.retry_config.max_attempts:
            attempts += 1
            try:
                result = self._make_request(instance, request_data)
                
                if result.get("status") == "success":
                    return result
                
                last_error = result.get("error")
                
                if attempts < contract.retry_config.max_attempts:
                    self._apply_retry_delay(contract.retry_config, attempts)
                
            except Exception as e:
                last_error = str(e)
                if attempts < contract.retry_config.max_attempts:
                    self._apply_retry_delay(contract.retry_config, attempts)
        
        return {"status": "error", "message": f"Max retries exceeded: {last_error}"}
    
    def _make_request(self, instance: Any, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """模拟请求调用"""
        import random
        if random.random() < instance.error_rate:
            return {"status": "error", "error": "Service unavailable"}
        
        import time
        time.sleep(instance.latency / 1000.0)
        
        return {
            "status": "success",
            "data": request_data,
            "instance": f"{instance.host}:{instance.port}",
            "latency": instance.latency
        }
    
    def _apply_retry_delay(self, config: RetryConfig, attempt: int):
        """应用重试延迟"""
        import time
        
        strategy = config.strategy
        if strategy == RetryStrategy.NO_RETRY:
            return
        
        delay_ms = 0
        
        if strategy == RetryStrategy.IMMEDIATE:
            delay_ms = 0
        elif strategy == RetryStrategy.FIXED_DELAY:
            delay_ms = config.initial_delay_ms
        elif strategy == RetryStrategy.EXPONENTIAL_BACKOFF:
            delay_ms = min(
                config.initial_delay_ms * (config.backoff_factor ** (attempt - 1)),
                config.max_delay_ms
            )
        elif strategy == RetryStrategy.JITTERED:
            base_delay = config.initial_delay_ms * (config.backoff_factor ** (attempt - 1))
            delay_ms = min(base_delay + random.uniform(0, base_delay), config.max_delay_ms)
        
        time.sleep(delay_ms / 1000.0)
    
    def update_sla_based_on_knowledge(self, service_id: str, knowledge_context: Dict[str, Any]):
        """基于知识图谱更新SLA配置"""
        contract = self.get_contract(service_id)
        if not contract:
            return
        
        sla = contract.sla
        
        # 根据知识上下文调整SLA参数
        if knowledge_context.get("peak_hour"):
            sla.latency_threshold_ms *= 1.5
            sla.error_rate_threshold *= 1.2
        
        if knowledge_context.get("critical_service"):
            sla.latency_threshold_ms = int(sla.latency_threshold_ms * 0.7)
            sla.availability_target = min(sla.availability_target + 0.001, 0.9999)
        
        if knowledge_context.get("degraded_dependencies"):
            sla.error_rate_threshold *= 1.3
        
        contract.sla = sla
    
    def get_sla_violations(self, service_id: str, metrics: Dict[str, Any]) -> List[str]:
        """检测SLA违规"""
        contract = self.get_contract(service_id)
        if not contract:
            return []
        
        violations = []
        sla = contract.sla
        
        if metrics.get("avg_latency", 0) > sla.latency_threshold_ms:
            violations.append(f"Latency violation: {metrics['avg_latency']}ms > {sla.latency_threshold_ms}ms")
        
        if metrics.get("error_rate", 0) > sla.error_rate_threshold:
            violations.append(f"Error rate violation: {metrics['error_rate']} > {sla.error_rate_threshold}")
        
        return violations

# 为了使用random模块
import random
