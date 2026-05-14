"""自适应服务网格使用示例"""
from services.adaptive_mesh import (
    AdaptiveServiceMesh, ServiceInstance, ServiceStatus,
    SLAConfig, CircuitBreakerConfig
)

# 创建服务网格实例
mesh = AdaptiveServiceMesh()

# 定义服务实例
instances = [
    ServiceInstance(
        service_id="payment-service",
        instance_id="payment-01",
        host="192.168.1.10",
        port=8080,
        status=ServiceStatus.HEALTHY,
        latency=150,
        error_rate=0.02,
        cpu_usage=45,
        memory_usage=60
    ),
    ServiceInstance(
        service_id="payment-service",
        instance_id="payment-02",
        host="192.168.1.11",
        port=8080,
        status=ServiceStatus.HEALTHY,
        latency=180,
        error_rate=0.01,
        cpu_usage=35,
        memory_usage=55
    ),
    ServiceInstance(
        service_id="payment-service",
        instance_id="payment-03",
        host="192.168.1.12",
        port=8080,
        status=ServiceStatus.DEGRADED,
        latency=350,
        error_rate=0.15,
        cpu_usage=85,
        memory_usage=90
    )
]

# 配置SLA和熔断器
sla_config = SLAConfig(
    latency_threshold_ms=500,
    error_rate_threshold=0.1,
    availability_target=0.999
)

cb_config = CircuitBreakerConfig(
    failure_threshold=30,
    success_threshold=5,
    timeout_seconds=15
)

# 初始化服务
mesh.init_service("payment-service", instances, sla_config, cb_config)

# 更新指标
mesh.update_service_metrics("payment-service", {
    "request_count": 1000,
    "success_rate": 0.98,
    "avg_latency": 175,
    "p95_latency": 250,
    "p99_latency": 400,
    "error_count": 20
})

# 更新知识上下文（模拟高峰期）
mesh.update_knowledge_context("payment-service", {
    "peak_hour": True,
    "critical_service": True,
    "degraded_dependencies": False
})

# 路由请求
result = mesh.route_request("payment-service", {
    "user_id": "user-123",
    "priority": "high",
    "region": "cn"
})

print("路由结果:", result)

# 获取服务状态
status = mesh.get_service_status_summary("payment-service")
print("服务状态:", status)

# 预测失败风险
prediction = mesh.predict_failure("payment-service")
print("失败预测:", prediction)

# 更新实例健康状态
mesh.update_instance_health("payment-03", {
    "healthy": False,
    "error_rate": 0.6,
    "latency": 500,
    "cpu_usage": 95,
    "memory_usage": 98
})

# 再次路由请求（此时payment-03已被标记为不健康）
result2 = mesh.route_request("payment-service", {
    "user_id": "user-456",
    "priority": "normal"
})

print("路由结果（实例状态更新后）:", result2)
