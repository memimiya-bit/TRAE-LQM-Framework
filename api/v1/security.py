"""认知安全治理API"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional, List
from services.security_governance import CognitiveSecurityGovernance

router = APIRouter(prefix="/api/v1/security", tags=["Cognitive Security Governance"])

# 全局安全治理实例
security_governance = CognitiveSecurityGovernance()

@router.post("/events")
async def process_event(event_data: Dict[str, Any]):
    """处理安全事件"""
    result = security_governance.process_event(event_data)
    return result

@router.get("/overview")
async def get_security_overview():
    """获取安全概览"""
    return security_governance.get_security_overview()

@router.get("/analysis")
async def analyze_activity(minutes: int = 30):
    """分析最近活动"""
    return security_governance.analyze_recent_activity(minutes)

@router.get("/users/{user_id}/profile")
async def get_user_profile(user_id: str):
    """获取用户安全档案"""
    profile = security_governance.get_user_security_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    return profile

@router.post("/users/{user_id}/baseline")
async def establish_baseline(user_id: str):
    """建立用户行为基线"""
    security_governance.establish_user_baseline(user_id)
    return {"status": "success", "message": f"Baseline established for user {user_id}"}

@router.post("/policies")
async def add_policy(policy: Dict[str, Any]):
    """添加安全策略"""
    security_governance.add_custom_policy(policy)
    return {"status": "success", "message": "Policy added successfully"}

@router.get("/policies")
async def get_policies():
    """获取所有策略"""
    policies = []
    for p in security_governance.response_engine.policies:
        policies.append({
            "policy_id": p.policy_id,
            "threat_level": p.threat_level,
            "min_confidence": p.min_confidence,
            "actions": [a.value for a in p.actions],
            "scope": p.scope.value,
            "enabled": p.enabled,
            "priority": p.priority
        })
    return policies

@router.get("/restrictions")
async def get_restrictions():
    """获取当前限制状态"""
    return security_governance.response_engine.get_active_restrictions()

@router.post("/restrictions/release")
async def release_restriction(target_type: str, target: str):
    """解除限制"""
    success = security_governance.release_restriction(target_type, target)
    if success:
        return {"status": "success", "message": f"{target_type} {target} released"}
    else:
        raise HTTPException(status_code=404, detail=f"No such {target_type}: {target}")

@router.post("/simulate")
async def simulate_threat(event_data: Dict[str, Any]):
    """模拟威胁事件"""
    # 添加模拟的异常指标
    event_data["metadata"] = event_data.get("metadata", {})
    event_data["metadata"]["simulated"] = True
    
    result = security_governance.process_event(event_data)
    return result

@router.get("/health")
async def security_health():
    """安全治理健康检查"""
    return {
        "status": "healthy",
        "service": "Cognitive Security Governance",
        "capabilities": [
            "behavior_perception",
            "threat_analysis",
            "autonomous_response",
            "knowledge_graph_integration"
        ]
    }

# 系统级集成端点
@router.post("/system/events")
async def system_event_ingestion(events: List[Dict[str, Any]]):
    """系统事件批量摄入（供其他服务调用）"""
    results = []
    for event in events:
        result = security_governance.process_event(event)
        results.append(result)
    return {"processed": len(results), "results": results}

@router.post("/system/threat_intelligence")
async def update_threat_intelligence(intelligence: Dict[str, Any]):
    """更新威胁情报（供威胁情报服务调用）"""
    from services.security_governance.threat_analysis import ThreatIntelligence, ThreatCategory, ThreatLevel
    
    intel = ThreatIntelligence(
        threat_id=intelligence.get("threat_id"),
        category=ThreatCategory(intelligence.get("category")),
        description=intelligence.get("description"),
        indicators=intelligence.get("indicators", []),
        severity=ThreatLevel(intelligence.get("severity")),
        confidence=intelligence.get("confidence", 0.8)
    )
    
    security_governance.threat_engine.load_threat_intelligence([intel])
    return {"status": "success", "message": "Threat intelligence updated"}

@router.get("/system/risk_score/{user_id}")
async def get_user_risk_score(user_id: str):
    """获取用户风险评分（供其他服务调用）"""
    profile = security_governance.get_user_security_profile(user_id)
    return {
        "user_id": user_id,
        "risk_score": profile.get("anomaly_score", 0),
        "threat_level": "high" if profile.get("anomaly_score", 0) > 0.7 else "medium" if profile.get("anomaly_score", 0) > 0.4 else "low"
    }
