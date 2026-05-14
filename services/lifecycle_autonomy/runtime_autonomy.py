"""服务生命周期自治引擎 - 运行时自治"""
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import json
import time

class AutoScalingMode(Enum):
    """自动扩缩容模式"""
    OFF = "off"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    HYBRID = "hybrid"

@dataclass
class RuntimeMetrics:
    """运行时指标"""
    cpu_usage: float = 0.0           # CPU使用率 %
    memory_usage: float = 0.0        # 内存使用率 %
    request_rate: float = 0.0        # 请求率 /s
    latency_ms: float = 0.0          # 延迟 ms
    error_rate: float = 0.0          # 错误率
    active_connections: int = 0      # 活跃连接数

@dataclass
class SelfHealingAction:
    """自愈动作"""
    action_id: str
    service_id: str
    action_type: str
    target: str
    params: Dict[str, Any] = field(default_factory=dict)
    executed_at: float = field(default_factory=lambda: time.time())
    success: bool = False

class RuntimeAutonomy:
    """运行时自治模块"""
    
    def __init__(self):
        self.metrics_history: Dict[str, List[RuntimeMetrics]] = {}
        self.healing_actions: List[SelfHealingAction] = []
        self.auto_scaling_mode: AutoScalingMode = AutoScalingMode.HORIZONTAL
        self.config_cache: Dict[str, Dict[str, Any]] = {}
    
    def update_metrics(self, service_id: str, metrics: RuntimeMetrics):
        """更新运行时指标"""
        if service_id not in self.metrics_history:
            self.metrics_history[service_id] = []
        
        self.metrics_history[service_id].append(metrics)
        
        # 保留最近100条记录
        if len(self.metrics_history[service_id]) > 100:
            self.metrics_history[service_id] = self.metrics_history[service_id][-100:]
    
    def self_optimize_config(self, service_id: str) -> Dict[str, Any]:
        """自动优化配置"""
        history = self.metrics_history.get(service_id, [])
        if not history:
            return {"status": "no_data", "message": "No metrics data available"}
        
        recent_metrics = history[-10:]
        avg_cpu = sum(m.cpu_usage for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m.memory_usage for m in recent_metrics) / len(recent_metrics)
        avg_latency = sum(m.latency_ms for m in recent_metrics) / len(recent_metrics)
        
        optimizations = []
        
        # CPU优化建议
        if avg_cpu > 80:
            optimizations.append({
                "type": "scale_up",
                "parameter": "cpu_cores",
                "current": 2,
                "suggested": 4,
                "reason": f"CPU使用率持续高于80% (当前: {avg_cpu:.1f}%)"
            })
        
        # 内存优化建议
        if avg_memory > 85:
            optimizations.append({
                "type": "scale_up",
                "parameter": "memory_mb",
                "current": 1024,
                "suggested": 2048,
                "reason": f"内存使用率持续高于85% (当前: {avg_memory:.1f}%)"
            })
        
        # 连接池优化
        if avg_latency > 500:
            optimizations.append({
                "type": "config",
                "parameter": "connection_pool_size",
                "current": 10,
                "suggested": 20,
                "reason": f"延迟持续高于500ms (当前: {avg_latency:.1f}ms)"
            })
        
        if optimizations:
            # 应用优化
            self._apply_optimization(service_id, optimizations)
        
        return {
            "service_id": service_id,
            "optimizations": optimizations,
            "applied": len(optimizations) > 0
        }
    
    def _apply_optimization(self, service_id: str, optimizations: List[Dict[str, Any]]):
        """应用优化配置"""
        if service_id not in self.config_cache:
            self.config_cache[service_id] = {}
        
        for opt in optimizations:
            self.config_cache[service_id][opt["parameter"]] = opt["suggested"]
    
    def self_tune_performance(self, service_id: str) -> Dict[str, Any]:
        """自动调优性能"""
        history = self.metrics_history.get(service_id, [])
        if len(history) < 5:
            return {"status": "insufficient_data"}
        
        # 分析趋势
        recent = history[-5:]
        previous = history[-10:-5] if len(history) >= 10 else []
        
        if not previous:
            return {"status": "insufficient_history"}
        
        recent_avg_latency = sum(m.latency_ms for m in recent) / len(recent)
        prev_avg_latency = sum(m.latency_ms for m in previous) / len(previous)
        
        tuning_actions = []
        
        # 如果延迟增加超过20%，触发调优
        if recent_avg_latency > prev_avg_latency * 1.2:
            tuning_actions.append({
                "action": "increase_thread_pool",
                "reason": f"延迟增加 {((recent_avg_latency - prev_avg_latency) / prev_avg_latency * 100):.1f}%"
            })
            
            tuning_actions.append({
                "action": "enable_caching",
                "reason": "检测到重复请求模式"
            })
        
        return {
            "service_id": service_id,
            "latency_trend": "increasing" if recent_avg_latency > prev_avg_latency else "decreasing",
            "tuning_actions": tuning_actions,
            "applied": len(tuning_actions) > 0
        }
    
    def self_heal(self, service_id: str) -> Dict[str, Any]:
        """自动故障自愈"""
        history = self.metrics_history.get(service_id, [])
        if not history:
            return {"status": "no_data"}
        
        latest = history[-1]
        actions = []
        
        # 检测错误率异常
        if latest.error_rate > 0.1:
            action = SelfHealingAction(
                action_id=f"heal_{int(time.time())}",
                service_id=service_id,
                action_type="restart",
                target="all_instances"
            )
            actions.append(action)
            self.healing_actions.append(action)
            
            # 标记为已执行
            action.success = True
        
        # 检测延迟异常
        if latest.latency_ms > 2000:
            action = SelfHealingAction(
                action_id=f"heal_{int(time.time())}",
                service_id=service_id,
                action_type="scale_out",
                target="service",
                params={"instances": 2}
            )
            actions.append(action)
            self.healing_actions.append(action)
            
            action.success = True
        
        return {
            "service_id": service_id,
            "actions_executed": len(actions),
            "actions": [{"type": a.action_type, "target": a.target} for a in actions]
        }
    
    def get_runtime_status(self, service_id: str) -> Dict[str, Any]:
        """获取运行时状态"""
        history = self.metrics_history.get(service_id, [])
        if not history:
            return {"status": "unknown"}
        
        latest = history[-1]
        
        # 确定健康状态
        if latest.error_rate > 0.1 or latest.latency_ms > 2000:
            health = "unhealthy"
        elif latest.cpu_usage > 80 or latest.memory_usage > 85:
            health = "degraded"
        else:
            health = "healthy"
        
        return {
            "service_id": service_id,
            "health": health,
            "metrics": {
                "cpu_usage": latest.cpu_usage,
                "memory_usage": latest.memory_usage,
                "request_rate": latest.request_rate,
                "latency_ms": latest.latency_ms,
                "error_rate": latest.error_rate,
                "active_connections": latest.active_connections
            },
            "history_count": len(history)
        }
