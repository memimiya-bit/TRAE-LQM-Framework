"""自适应服务网格API"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional, List
from services.adaptive_mesh import (
    AdaptiveServiceMesh, ServiceInstance, ServiceStatus,
    SLAConfig, CircuitBreakerConfig
)

router = APIRouter(prefix="/api/v1/mesh", tags=["Adaptive Service Mesh"])

# 全局服务网格实例
service_mesh = AdaptiveServiceMesh()

@router.post("/services")
async def register_service(service_data: Dict[str, Any]):
    """注册服务"""
    service_id = service_data.get("service_id")
    if not service_id:
        raise HTTPException(status_code=400, detail="service_id is required")
    
    instances_data = service_data.get("instances", [])
    instances = []
    
    for inst_data in instances_data:
        instance = ServiceInstance(
            service_id=service_id,
            instance_id=inst_data.get("instance_id"),
            host=inst_data.get("host", "localhost"),
            port=inst_data.get("port", 8080),
            status=ServiceStatus(inst_data.get("status", "healthy")),
            latency=inst_data.get("latency", 0),
            error_rate=inst_data.get("error_rate", 0),
            cpu_usage=inst_data.get("cpu_usage", 0),
            memory_usage=inst_data.get("memory_usage", 0)
        )
        instances.append(instance)
    
    sla_config = SLAConfig(
        latency_threshold_ms=service_data.get("sla", {}).get("latency_threshold_ms", 1000),
        error_rate_threshold=service_data.get("sla", {}).get("error_rate_threshold", 0.05),
        availability_target=service_data.get("sla", {}).get("availability_target", 0.999)
    )
    
    cb_config = CircuitBreakerConfig(
        failure_threshold=service_data.get("circuit_breaker", {}).get("failure_threshold", 50),
        success_threshold=service_data.get("circuit_breaker", {}).get("success_threshold", 5),
        timeout_seconds=service_data.get("circuit_breaker", {}).get("timeout_seconds", 30)
    )
    
    service_mesh.init_service(service_id, instances, sla_config, cb_config)
    
    return {"status": "success", "message": f"Service {service_id} registered"}

@router.put("/services/{service_id}/metrics")
async def update_metrics(service_id: str, metrics: Dict[str, Any]):
    """更新服务指标"""
    service_mesh.update_service_metrics(service_id, metrics)
    return {"status": "success", "message": "Metrics updated"}

@router.put("/services/{service_id}/instances/{instance_id}/health")
async def update_instance_health(service_id: str, instance_id: str, health_data: Dict[str, Any]):
    """更新实例健康状态"""
    service_mesh.update_instance_health(service_id, instance_id, health_data)
    return {"status": "success", "message": "Health status updated"}

@router.post("/services/{service_id}/route")
async def route_request(service_id: str, request_context: Dict[str, Any]):
    """路由请求"""
    result = service_mesh.route_request(service_id, request_context)
    
    if result.get("status") == "circuit_open":
        raise HTTPException(status_code=503, detail=result.get("message"))
    
    if result.get("status") == "no_instances":
        raise HTTPException(status_code=503, detail=result.get("message"))
    
    return result

@router.get("/services/{service_id}/status")
async def get_service_status(service_id: str):
    """获取服务状态"""
    status = service_mesh.get_service_status_summary(service_id)
    if not status:
        raise HTTPException(status_code=404, detail="Service not found")
    return status

@router.get("/services")
async def get_all_services():
    """获取所有服务状态"""
    return service_mesh.get_service_status_summary()

@router.post("/services/{service_id}/knowledge")
async def update_knowledge_context(service_id: str, context: Dict[str, Any]):
    """更新知识上下文"""
    service_mesh.update_knowledge_context(service_id, context)
    return {"status": "success", "message": "Knowledge context updated"}

@router.get("/services/{service_id}/predict")
async def predict_failure(service_id: str, prediction_window: int = 60):
    """预测服务失败风险"""
    result = service_mesh.predict_failure(service_id, prediction_window)
    return result

@router.get("/health")
async def mesh_health():
    """服务网格健康检查"""
    return {
        "status": "healthy",
        "services": len(service_mesh.perception.services),
        "description": "Adaptive Service Mesh is running"
    }
