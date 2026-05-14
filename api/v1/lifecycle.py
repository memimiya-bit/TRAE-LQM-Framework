"""服务生命周期自治引擎API"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional, List
from services.lifecycle_autonomy import ServiceLifecycleAutonomy

router = APIRouter(prefix="/api/v1/lifecycle", tags=["Service Lifecycle Autonomy"])

# 全局生命周期自治实例
lifecycle_engine = ServiceLifecycleAutonomy()

@router.post("/services")
async def register_service(service_id: str, name: str, metadata: Optional[Dict[str, Any]] = None):
    """注册服务"""
    lifecycle_engine.register_service(service_id, name, metadata)
    return {"status": "success", "message": f"Service {service_id} registered"}

@router.get("/services")
async def get_all_services():
    """获取所有服务状态"""
    return lifecycle_engine.get_all_services()

@router.get("/services/{service_id}")
async def get_service_overview(service_id: str):
    """获取服务生命周期概览"""
    result = lifecycle_engine.get_service_overview(service_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@router.put("/services/{service_id}/metrics")
async def update_metrics(service_id: str, metrics: Dict[str, Any]):
    """更新服务指标"""
    lifecycle_engine.update_service_metrics(service_id, metrics)
    return {"status": "success", "message": "Metrics updated"}

@router.put("/services/{service_id}/value-cost")
async def update_value_cost(service_id: str, value: Dict[str, float], cost: Dict[str, float]):
    """更新价值成本数据"""
    lifecycle_engine.update_service_value_cost(service_id, value, cost)
    return {"status": "success", "message": "Value-cost data updated"}

@router.get("/services/{service_id}/assessment")
async def get_assessment(service_id: str):
    """获取生命周期评估"""
    return lifecycle_engine.lifecycle_assessment(service_id)

@router.post("/services/{service_id}/deployment/plan")
async def plan_deployment(service_id: str, target_version: str, strategy: Optional[str] = None):
    """规划部署"""
    return lifecycle_engine.plan_deployment(service_id, target_version, strategy)

@router.post("/deployment/{plan_id}/execute")
async def execute_deployment(plan_id: str):
    """执行部署"""
    try:
        return lifecycle_engine.execute_deployment(plan_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/services/{service_id}/optimize")
async def run_optimization(service_id: str):
    """执行运行时优化"""
    return lifecycle_engine.runtime_optimization(service_id)

@router.post("/services/{service_id}/retirement/plan")
async def plan_retirement(service_id: str):
    """规划退役"""
    return lifecycle_engine.plan_retirement(service_id)

@router.post("/retirement/{plan_id}/execute")
async def execute_retirement(plan_id: str):
    """执行退役"""
    return lifecycle_engine.execute_retirement(plan_id)

@router.get("/retirement/status")
async def get_retirement_status(service_id: Optional[str] = None):
    """获取退役状态"""
    return lifecycle_engine.retirement.get_retirement_status(service_id)

@router.post("/governance/run")
async def run_autonomous_governance():
    """执行自治治理"""
    return lifecycle_engine.autonomous_governance()

@router.get("/health")
async def lifecycle_health():
    """生命周期自治引擎健康检查"""
    return {
        "status": "healthy",
        "service": "Service Lifecycle Autonomy",
        "capabilities": [
            "lifecycle_assessment",
            "deployment_autonomy",
            "runtime_optimization",
            "retirement_autonomy",
            "autonomous_governance"
        ],
        "total_services": len(lifecycle_engine.decision_center.services)
    }

# 系统级集成端点
@router.post("/system/services/batch")
async def batch_register_services(services: List[Dict[str, Any]]):
    """批量注册服务（供其他服务调用）"""
    for service in services:
        lifecycle_engine.register_service(
            service_id=service["service_id"],
            name=service["name"],
            metadata=service.get("metadata")
        )
    return {"status": "success", "registered": len(services)}

@router.post("/system/assessments/batch")
async def batch_assess_services(service_ids: List[str]):
    """批量评估服务（供其他服务调用）"""
    results = []
    for service_id in service_ids:
        assessment = lifecycle_engine.lifecycle_assessment(service_id)
        results.append(assessment)
    return {"results": results}

@router.get("/system/recommendations")
async def get_system_recommendations():
    """获取系统级推荐（供系统管理器调用）"""
    services = lifecycle_engine.get_all_services()
    
    recommendations = {
        "scale_up": [],
        "optimize": [],
        "deprecate": [],
        "retire": []
    }
    
    for service in services:
        if service.get("overall_health"):
            if service["overall_health"] > 0.8:
                recommendations["scale_up"].append(service["service_id"])
            elif service["overall_health"] > 0.6:
                recommendations["optimize"].append(service["service_id"])
            elif service["overall_health"] > 0.4:
                recommendations["deprecate"].append(service["service_id"])
            else:
                recommendations["retire"].append(service["service_id"])
    
    return recommendations
