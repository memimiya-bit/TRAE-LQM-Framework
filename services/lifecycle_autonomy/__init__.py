"""服务生命周期自治引擎主模块"""
from typing import Dict, Any, Optional, List
from .decision_center import LifecycleDecisionCenter, ServiceInfo, ServicePhase, ServiceHealth, ValueScore, CostScore
from .deployment_autonomy import DeploymentAutonomy, DeploymentPlan, DeploymentStrategy, DeploymentStatus
from .runtime_autonomy import RuntimeAutonomy, RuntimeMetrics, AutoScalingMode
from .retirement_autonomy import RetirementAutonomy, RetirementPlan, RetirementPhase
import time

class ServiceLifecycleAutonomy:
    """服务生命周期自治引擎"""
    
    def __init__(self):
        self.decision_center = LifecycleDecisionCenter()
        self.deployment = DeploymentAutonomy()
        self.runtime = RuntimeAutonomy()
        self.retirement = RetirementAutonomy()
    
    def register_service(self, service_id: str, name: str, metadata: Dict[str, Any] = None):
        """注册服务"""
        service = ServiceInfo(
            service_id=service_id,
            name=name,
            phase=ServicePhase.PLANNING,
            health=ServiceHealth.HEALTHY,
            metadata=metadata or {}
        )
        self.decision_center.register_service(service)
    
    def update_service_metrics(self, service_id: str, metrics: Dict[str, Any]):
        """更新服务指标"""
        # 更新运行时指标
        runtime_metrics = RuntimeMetrics(
            cpu_usage=metrics.get("cpu_usage", 0.0),
            memory_usage=metrics.get("memory_usage", 0.0),
            request_rate=metrics.get("request_rate", 0.0),
            latency_ms=metrics.get("latency_ms", 0.0),
            error_rate=metrics.get("error_rate", 0.0),
            active_connections=metrics.get("active_connections", 0)
        )
        self.runtime.update_metrics(service_id, runtime_metrics)
        
        # 更新决策中心的服务状态
        if metrics.get("health"):
            health = ServiceHealth(metrics["health"])
            self.decision_center.update_service_status(service_id, ServicePhase.RUNNING, health)
    
    def update_service_value_cost(self, service_id: str, value: Dict[str, float], cost: Dict[str, float]):
        """更新价值成本数据"""
        if service_id not in self.decision_center.services:
            return
        
        service = self.decision_center.services[service_id]
        
        # 更新元数据中的价值成本信息
        service.metadata.update(value)
        service.metadata.update(cost)
        service.last_updated = time.time()
    
    def lifecycle_assessment(self, service_id: str) -> Dict[str, Any]:
        """执行生命周期评估"""
        # 获取决策
        assessment = self.decision_center.make_decision(service_id)
        
        # 获取运行时状态
        runtime_status = self.runtime.get_runtime_status(service_id)
        
        # 获取依赖风险分析
        dependencies = self.retirement.analyze_dependencies(service_id)
        
        return {
            "service_id": service_id,
            "assessment": {
                "overall_health": assessment.overall_health,
                "recommendation": assessment.recommendation.value,
                "confidence": assessment.confidence,
                "value_score": {
                    "business_value": assessment.value_score.business_value,
                    "usage_frequency": assessment.value_score.usage_frequency,
                    "user_satisfaction": assessment.value_score.user_satisfaction,
                    "strategic_importance": assessment.value_score.strategic_importance
                },
                "cost_score": {
                    "resource_cost": assessment.cost_score.resource_cost,
                    "maintenance_cost": assessment.cost_score.maintenance_cost,
                    "complexity": assessment.cost_score.complexity,
                    "technical_debt": assessment.cost_score.technical_debt
                }
            },
            "runtime_status": runtime_status,
            "dependency_risk": dependencies
        }
    
    def plan_deployment(self, service_id: str, target_version: str, strategy: str = None) -> Dict[str, Any]:
        """规划部署"""
        # 创建部署计划
        deployment_strategy = DeploymentStrategy(strategy) if strategy else None
        plan = self.deployment.create_deployment_plan(service_id, target_version, deployment_strategy)
        
        # 评估风险
        risk = self.deployment.assess_deployment_risk(service_id, plan)
        
        # 估算容量
        capacity = self.deployment.estimate_capacity(service_id, {"current_rps": 100, "peak_rps": 200})
        
        return {
            "plan_id": plan.plan_id,
            "strategy": plan.strategy.value,
            "target_version": plan.target_version,
            "risk_assessment": risk,
            "capacity_plan": capacity
        }
    
    def execute_deployment(self, plan_id: str) -> Dict[str, Any]:
        """执行部署"""
        record = self.deployment.execute_deployment(plan_id)
        
        # 更新服务状态
        plan = self.deployment.plans.get(plan_id)
        if plan and record.status == DeploymentStatus.SUCCESS:
            self.decision_center.update_service_status(plan.service_id, ServicePhase.DEPLOYED, ServiceHealth.HEALTHY)
        
        return {
            "deployment_id": record.deployment_id,
            "status": record.status.value,
            "started_at": record.started_at,
            "completed_at": record.completed_at,
            "metrics": record.metrics
        }
    
    def runtime_optimization(self, service_id: str) -> Dict[str, Any]:
        """执行运行时优化"""
        # 自动优化配置
        config_opt = self.runtime.self_optimize_config(service_id)
        
        # 自动性能调优
        perf_tune = self.runtime.self_tune_performance(service_id)
        
        # 自动故障自愈
        heal_result = self.runtime.self_heal(service_id)
        
        return {
            "service_id": service_id,
            "config_optimization": config_opt,
            "performance_tuning": perf_tune,
            "self_healing": heal_result
        }
    
    def plan_retirement(self, service_id: str) -> Dict[str, Any]:
        """规划退役"""
        # 创建退役计划
        plan = self.retirement.create_retirement_plan(service_id)
        
        # 评估服务价值
        value_eval = self.retirement.evaluate_service_value(service_id)
        
        # 分析依赖关系
        dependencies = self.retirement.analyze_dependencies(service_id)
        
        # 规划迁移步骤
        migration_steps = self.retirement.plan_dependency_migration(service_id, dependencies)
        
        # 创建迁移任务
        tasks = self.retirement.create_migration_tasks(plan.plan_id, migration_steps)
        
        return {
            "plan_id": plan.plan_id,
            "service_id": service_id,
            "value_assessment": value_eval,
            "dependencies": dependencies,
            "migration_steps": migration_steps,
            "task_count": len(tasks)
        }
    
    def execute_retirement(self, plan_id: str) -> Dict[str, Any]:
        """执行退役"""
        # 执行迁移
        migration_result = self.retirement.execute_migration(plan_id)
        
        if migration_result.get("status") == "migration_completed":
            # 完成退役
            completion_result = self.retirement.complete_retirement(plan_id)
            return completion_result
        
        return migration_result
    
    def get_service_overview(self, service_id: str) -> Dict[str, Any]:
        """获取服务生命周期概览"""
        if service_id not in self.decision_center.services:
            return {"error": "Service not found"}
        
        service = self.decision_center.services[service_id]
        assessment = self.decision_center.assessments.get(service_id)
        runtime_status = self.runtime.get_runtime_status(service_id)
        
        return {
            "service_id": service_id,
            "name": service.name,
            "phase": service.phase.value,
            "health": service.health.value,
            "created_at": service.created_at,
            "last_updated": service.last_updated,
            "overall_health": assessment.overall_health if assessment else None,
            "recommendation": assessment.recommendation.value if assessment else None,
            "runtime_health": runtime_status.get("health")
        }
    
    def get_all_services(self) -> List[Dict[str, Any]]:
        """获取所有服务状态"""
        services = []
        
        for service_id, service in self.decision_center.services.items():
            assessment = self.decision_center.assessments.get(service_id)
            
            services.append({
                "service_id": service_id,
                "name": service.name,
                "phase": service.phase.value,
                "health": service.health.value,
                "overall_health": assessment.overall_health if assessment else None,
                "recommendation": assessment.recommendation.value if assessment else "unknown"
            })
        
        return services
    
    def autonomous_governance(self) -> Dict[str, Any]:
        """执行自治治理"""
        actions = []
        
        # 对每个服务进行评估并执行相应动作
        for service_id, service in self.decision_center.services.items():
            assessment = self.decision_center.make_decision(service_id)
            
            if assessment.recommendation.value == "scale_up":
                actions.append({
                    "service_id": service_id,
                    "action": "scale_up",
                    "reason": "High value score",
                    "confidence": assessment.confidence
                })
            elif assessment.recommendation.value == "optimize":
                self.runtime_optimization(service_id)
                actions.append({
                    "service_id": service_id,
                    "action": "optimize",
                    "reason": "Medium health score",
                    "confidence": assessment.confidence
                })
            elif assessment.recommendation.value == "deprecate":
                self.plan_retirement(service_id)
                actions.append({
                    "service_id": service_id,
                    "action": "plan_deprecation",
                    "reason": "Low health score",
                    "confidence": assessment.confidence
                })
            elif assessment.recommendation.value == "retire":
                plan = self.retirement.create_retirement_plan(service_id)
                self.execute_retirement(plan.plan_id)
                actions.append({
                    "service_id": service_id,
                    "action": "retire",
                    "reason": "Critical health score",
                    "confidence": assessment.confidence
                })
        
        return {
            "governance_executed": True,
            "actions_taken": len(actions),
            "actions": actions
        }
