"""智能流量决策引擎"""
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import math

class LoadBalancingStrategy(Enum):
    """负载均衡策略"""
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    LEAST_LATENCY = "least_latency"
    RANDOM = "random"
    WEIGHTED = "weighted"
    ADAPTIVE = "adaptive"

class CircuitBreakerState(Enum):
    """熔断状态"""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

@dataclass
class CircuitBreakerConfig:
    """熔断配置"""
    failure_threshold: int = 50
    success_threshold: int = 5
    timeout_seconds: int = 30
    sliding_window_size: int = 100

@dataclass
class CircuitBreaker:
    """熔断器实例"""
    service_id: str
    config: CircuitBreakerConfig
    state: CircuitBreakerState = CircuitBreakerState.CLOSED
    failure_count: int = 0
    success_count: int = 0
    last_state_change: float = 0.0

class TrafficDecisionEngine:
    """智能流量决策引擎"""
    
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.routing_rules: List[Dict[str, Any]] = []
        self.connection_counts: Dict[str, int] = {}
        self.strategy: LoadBalancingStrategy = LoadBalancingStrategy.ADAPTIVE
    
    def init_circuit_breaker(self, service_id: str, config: Optional[CircuitBreakerConfig] = None):
        """初始化熔断器"""
        if service_id not in self.circuit_breakers:
            self.circuit_breakers[service_id] = CircuitBreaker(
                service_id=service_id,
                config=config or CircuitBreakerConfig()
            )
    
    def update_circuit_breaker(self, service_id: str, success: bool):
        """更新熔断器状态"""
        if service_id not in self.circuit_breakers:
            return
        
        cb = self.circuit_breakers[service_id]
        
        if cb.state == CircuitBreakerState.OPEN:
            return
        
        if success:
            cb.success_count += 1
            cb.failure_count = 0
            if cb.state == CircuitBreakerState.HALF_OPEN:
                if cb.success_count >= cb.config.success_threshold:
                    cb.state = CircuitBreakerState.CLOSED
                    cb.success_count = 0
        else:
            cb.failure_count += 1
            cb.success_count = 0
            if cb.failure_count >= cb.config.failure_threshold:
                cb.state = CircuitBreakerState.OPEN
                cb.last_state_change = time.time()
    
    def is_circuit_open(self, service_id: str) -> bool:
        """检查熔断器是否打开"""
        if service_id not in self.circuit_breakers:
            return False
        
        cb = self.circuit_breakers[service_id]
        
        if cb.state == CircuitBreakerState.OPEN:
            # 检查是否超时，尝试半开
            if time.time() - cb.last_state_change > cb.config.timeout_seconds:
                cb.state = CircuitBreakerState.HALF_OPEN
                return False
            return True
        
        return False
    
    def select_instance(self, service_id: str, instances: List[Any]) -> Optional[Any]:
        """选择目标实例"""
        if not instances:
            return None
        
        healthy_instances = [inst for inst in instances 
                            if inst.status.value == "healthy"]
        if not healthy_instances:
            return None
        
        if self.strategy == LoadBalancingStrategy.ROUND_ROBIN:
            return self._round_robin_select(service_id, healthy_instances)
        elif self.strategy == LoadBalancingStrategy.LEAST_LATENCY:
            return self._least_latency_select(healthy_instances)
        elif self.strategy == LoadBalancingStrategy.LEAST_CONNECTIONS:
            return self._least_connections_select(service_id, healthy_instances)
        elif self.strategy == LoadBalancingStrategy.ADAPTIVE:
            return self._adaptive_select(service_id, healthy_instances)
        else:
            return random.choice(healthy_instances)
    
    def _round_robin_select(self, service_id: str, instances: List[Any]) -> Any:
        """轮询选择"""
        if service_id not in self.connection_counts:
            self.connection_counts[service_id] = 0
        
        idx = self.connection_counts[service_id] % len(instances)
        self.connection_counts[service_id] += 1
        return instances[idx]
    
    def _least_latency_select(self, instances: List[Any]) -> Any:
        """最小延迟选择"""
        return min(instances, key=lambda x: x.latency)
    
    def _least_connections_select(self, service_id: str, instances: List[Any]) -> Any:
        """最少连接选择"""
        if service_id not in self.connection_counts:
            self.connection_counts[service_id] = 0
        
        return random.choice(instances)
    
    def _adaptive_select(self, service_id: str, instances: List[Any]) -> Any:
        """自适应选择 - 综合考虑延迟、负载和健康度"""
        scores = []
        for inst in instances:
            latency_score = 1.0 / (inst.latency + 0.001)
            health_score = 1.0 - inst.error_rate
            load_score = 1.0 - ((inst.cpu_usage + inst.memory_usage) / 200.0)
            total_score = latency_score * 0.4 + health_score * 0.3 + load_score * 0.3
            scores.append((inst, total_score))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        
        # 带权重的随机选择，高分优先
        weights = [math.pow(score, 2) for _, score in scores]
        total_weight = sum(weights)
        if total_weight == 0:
            return scores[0][0]
        
        random_val = random.random() * total_weight
        cumulative = 0.0
        for inst, score in scores:
            cumulative += math.pow(score, 2)
            if cumulative >= random_val:
                return inst
        
        return scores[0][0]
    
    def add_routing_rule(self, rule: Dict[str, Any]):
        """添加路由规则"""
        self.routing_rules.append(rule)
    
    def evaluate_rules(self, request_context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """评估路由规则"""
        for rule in sorted(self.routing_rules, key=lambda x: x.get('priority', 1), reverse=True):
            if self._match_conditions(request_context, rule.get('conditions', {})):
                return rule.get('actions', {})
        return None
    
    def _match_conditions(self, context: Dict[str, Any], conditions: Dict[str, Any]) -> bool:
        """匹配条件"""
        for key, value in conditions.items():
            if key not in context:
                return False
            if context[key] != value:
                return False
        return True
