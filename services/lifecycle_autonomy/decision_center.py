"""服务生命周期自治引擎 - 生命周期决策中心"""
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
import time

class ServicePhase(Enum):
    """服务阶段"""
    PLANNING = "planning"
    DEVELOPMENT = "development"
    TESTING = "testing"
    DEPLOYED = "deployed"
    RUNNING = "running"
    DEPRECATED = "deprecated"
    RETIRED = "retired"

class ServiceHealth(Enum):
    """服务健康状态"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

class LifecycleDecision(Enum):
    """生命周期决策"""
    CONTINUE = "continue"
    OPTIMIZE = "optimize"
    DEPRECATE = "deprecate"
    RETIRE = "retire"
    SCALE_UP = "scale_up"
    SCALE_DOWN = "scale_down"

@dataclass
class ServiceInfo:
    """服务信息"""
    service_id: str
    name: str
    phase: ServicePhase
    health: ServiceHealth = ServiceHealth.HEALTHY
    created_at: float = field(default_factory=lambda: time.time())
    last_updated: float = field(default_factory=lambda: time.time())
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ValueScore:
    """价值评分"""
    business_value: float = 0.0      # 业务价值 0-1
    usage_frequency: float = 0.0     # 使用频率 0-1
    user_satisfaction: float = 0.0   # 用户满意度 0-1
    strategic_importance: float = 0.0 # 战略重要性 0-1

@dataclass
class CostScore:
    """成本评分"""
    resource_cost: float = 0.0       # 资源成本 0-1 (越高成本越高)
    maintenance_cost: float = 0.0    # 维护成本 0-1
    complexity: float = 0.0          # 复杂度 0-1
    technical_debt: float = 0.0      # 技术债务 0-1

@dataclass
class LifecycleAssessment:
    """生命周期评估"""
    service_id: str
    value_score: ValueScore
    cost_score: CostScore
    overall_health: float = 0.0
    recommendation: LifecycleDecision = LifecycleDecision.CONTINUE
    confidence: float = 0.0
    timestamp: float = field(default_factory=lambda: time.time())

class LifecycleDecisionCenter:
    """生命周期决策中心"""
    
    def __init__(self):
        self.services: Dict[str, ServiceInfo] = {}
        self.assessments: Dict[str, LifecycleAssessment] = {}
    
    def register_service(self, service_info: ServiceInfo):
        """注册服务"""
        self.services[service_info.service_id] = service_info
    
    def update_service_status(self, service_id: str, phase: ServicePhase, health: ServiceHealth):
        """更新服务状态"""
        if service_id in self.services:
            self.services[service_id].phase = phase
            self.services[service_id].health = health
            self.services[service_id].last_updated = time.time()
    
    def assess_value_cost(self, service_id: str, value: ValueScore, cost: CostScore) -> Tuple[float, float]:
        """评估价值-成本比"""
        # 综合价值评分 (权重: 业务价值0.3, 使用频率0.2, 用户满意度0.25, 战略重要性0.25)
        value_total = (
            value.business_value * 0.3 +
            value.usage_frequency * 0.2 +
            value.user_satisfaction * 0.25 +
            value.strategic_importance * 0.25
        )
        
        # 综合成本评分 (权重: 资源成本0.25, 维护成本0.3, 复杂度0.25, 技术债务0.2)
        cost_total = (
            cost.resource_cost * 0.25 +
            cost.maintenance_cost * 0.3 +
            cost.complexity * 0.25 +
            cost.technical_debt * 0.2
        )
        
        return value_total, cost_total
    
    def assess_technical_debt(self, service_id: str, metrics: Dict[str, Any]) -> float:
        """评估技术债务"""
        # 代码质量指标
        code_coverage = metrics.get("code_coverage", 0.5)
        cyclomatic_complexity = metrics.get("cyclomatic_complexity", 10)
        code_smells = metrics.get("code_smells", 0)
        
        # 债务评分 (越低越好，转换为0-1，越高债务越多)
        debt_score = (
            (1 - code_coverage) * 0.3 +
            min(cyclomatic_complexity / 50, 1) * 0.3 +
            min(code_smells / 100, 1) * 0.4
        )
        
        return debt_score
    
    def analyze_dependency_risk(self, service_id: str, dependencies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析依赖风险"""
        high_risk = []
        medium_risk = []
        low_risk = []
        
        for dep in dependencies:
            risk_score = 0.0
            
            # 基于版本状态评估
            if dep.get("outdated", False):
                risk_score += 0.3
            
            # 基于维护状态评估
            if dep.get("unmaintained", False):
                risk_score += 0.4
            
            # 基于安全漏洞评估
            if dep.get("vulnerabilities", 0) > 0:
                risk_score += min(dep["vulnerabilities"] * 0.1, 0.3)
            
            if risk_score > 0.6:
                high_risk.append(dep["name"])
            elif risk_score > 0.3:
                medium_risk.append(dep["name"])
            else:
                low_risk.append(dep["name"])
        
        return {
            "high_risk": high_risk,
            "medium_risk": medium_risk,
            "low_risk": low_risk,
            "overall_risk": len(high_risk) / len(dependencies) if dependencies else 0
        }
    
    def plan_evolution_path(self, service_id: str, current_phase: ServicePhase) -> List[Dict[str, Any]]:
        """规划演进路径"""
        paths = []
        
        if current_phase == ServicePhase.PLANNING:
            paths = [
                {"phase": "development", "estimated_weeks": 2-4, "milestones": ["需求分析", "架构设计"]},
                {"phase": "testing", "estimated_weeks": 1-2, "milestones": ["单元测试", "集成测试"]},
                {"phase": "deployed", "estimated_weeks": 1, "milestones": ["灰度发布", "全量上线"]}
            ]
        elif current_phase == ServicePhase.RUNNING:
            paths = [
                {"phase": "optimization", "estimated_weeks": 2-3, "milestones": ["性能分析", "优化实施"]},
                {"phase": "monitoring", "estimated_weeks": -1, "milestones": ["持续监控", "定期评估"]}
            ]
        elif current_phase == ServicePhase.DEPRECATED:
            paths = [
                {"phase": "migration", "estimated_weeks": 4-8, "milestones": ["依赖迁移", "数据迁移"]},
                {"phase": "retired", "estimated_weeks": 1, "milestones": ["服务下线", "文档归档"]}
            ]
        
        return paths
    
    def make_decision(self, service_id: str) -> LifecycleAssessment:
        """做出生命周期决策"""
        if service_id not in self.services:
            return LifecycleAssessment(service_id=service_id, value_score=ValueScore(), cost_score=CostScore())
        
        service = self.services[service_id]
        
        # 获取当前评估数据
        value = ValueScore(
            business_value=service.metadata.get("business_value", 0.5),
            usage_frequency=service.metadata.get("usage_frequency", 0.5),
            user_satisfaction=service.metadata.get("user_satisfaction", 0.7),
            strategic_importance=service.metadata.get("strategic_importance", 0.5)
        )
        
        cost = CostScore(
            resource_cost=service.metadata.get("resource_cost", 0.3),
            maintenance_cost=service.metadata.get("maintenance_cost", 0.3),
            complexity=service.metadata.get("complexity", 0.4),
            technical_debt=service.metadata.get("technical_debt", 0.3)
        )
        
        value_total, cost_total = self.assess_value_cost(service_id, value, cost)
        
        # 计算综合健康度
        health_score = {
            ServiceHealth.HEALTHY: 1.0,
            ServiceHealth.DEGRADED: 0.5,
            ServiceHealth.UNHEALTHY: 0.2
        }.get(service.health, 0.5)
        
        overall_health = (value_total * 0.4 + (1 - cost_total) * 0.4 + health_score * 0.2)
        
        # 做出决策
        recommendation = LifecycleDecision.CONTINUE
        confidence = 0.7
        
        if overall_health > 0.8:
            recommendation = LifecycleDecision.SCALE_UP
            confidence = 0.85
        elif overall_health > 0.6:
            recommendation = LifecycleDecision.CONTINUE
            confidence = 0.8
        elif overall_health > 0.4:
            recommendation = LifecycleDecision.OPTIMIZE
            confidence = 0.75
        elif overall_health > 0.2:
            recommendation = LifecycleDecision.DEPRECATE
            confidence = 0.7
        else:
            recommendation = LifecycleDecision.RETIRE
            confidence = 0.85
        
        assessment = LifecycleAssessment(
            service_id=service_id,
            value_score=value,
            cost_score=cost,
            overall_health=overall_health,
            recommendation=recommendation,
            confidence=confidence
        )
        
        self.assessments[service_id] = assessment
        return assessment
    
    def get_all_assessments(self) -> List[LifecycleAssessment]:
        """获取所有评估结果"""
        return list(self.assessments.values())
