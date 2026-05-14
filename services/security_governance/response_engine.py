"""认知安全治理 - 自主响应引擎"""
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import json
import time

class ResponseAction(Enum):
    """响应动作"""
    NONE = "none"
    ALERT = "alert"
    BLOCK = "block"
    QUARANTINE = "quarantine"
    REVOKE_ACCESS = "revoke_access"
    ROLLBACK = "rollback"
    NOTIFY = "notify"
    THROTTLE = "throttle"
    INVESTIGATE = "investigate"

class PolicyScope(Enum):
    """策略作用范围"""
    GLOBAL = "global"
    USER = "user"
    IP = "ip"
    RESOURCE = "resource"

@dataclass
class SecurityPolicy:
    """安全策略"""
    policy_id: str
    threat_level: str
    min_confidence: float
    actions: List[ResponseAction]
    scope: PolicyScope
    enabled: bool = True
    priority: int = 1

@dataclass
class ResponseDecision:
    """响应决策"""
    decision_id: str
    threat_id: str
    threat_level: str
    actions: List[ResponseAction]
    scope: PolicyScope
    target: str
    justification: str
    timestamp: float = field(default_factory=lambda: time.time())
    executed: bool = False

class AutonomousResponseEngine:
    """自主响应引擎 - 策略自动调整与隔离决策"""
    
    def __init__(self):
        self.policies: List[SecurityPolicy] = []
        self.decisions: List[ResponseDecision] = []
        self.quarantined_ips: List[str] = []
        self.revoked_users: List[str] = []
    
    def load_policy(self, policy: SecurityPolicy):
        """加载安全策略"""
        self.policies.append(policy)
    
    def set_default_policies(self):
        """设置默认策略"""
        default_policies = [
            SecurityPolicy(
                policy_id="policy_critical",
                threat_level="critical",
                min_confidence=0.8,
                actions=[ResponseAction.BLOCK, ResponseAction.QUARANTINE, ResponseAction.NOTIFY],
                scope=PolicyScope.GLOBAL,
                priority=100
            ),
            SecurityPolicy(
                policy_id="policy_high",
                threat_level="high",
                min_confidence=0.6,
                actions=[ResponseAction.BLOCK, ResponseAction.NOTIFY],
                scope=PolicyScope.IP,
                priority=50
            ),
            SecurityPolicy(
                policy_id="policy_medium",
                threat_level="medium",
                min_confidence=0.4,
                actions=[ResponseAction.THROTTLE, ResponseAction.NOTIFY],
                scope=PolicyScope.USER,
                priority=20
            ),
            SecurityPolicy(
                policy_id="policy_low",
                threat_level="low",
                min_confidence=0.2,
                actions=[ResponseAction.ALERT, ResponseAction.INVESTIGATE],
                scope=PolicyScope.USER,
                priority=10
            )
        ]
        self.policies.extend(default_policies)
    
    def evaluate_policies(self, threat_level: str, confidence: float, 
                         context: Dict[str, Any]) -> ResponseDecision:
        """评估策略并生成响应决策"""
        # 按优先级排序策略
        sorted_policies = sorted(self.policies, key=lambda p: p.priority, reverse=True)
        
        for policy in sorted_policies:
            if not policy.enabled:
                continue
            
            # 检查威胁等级匹配
            if policy.threat_level != threat_level:
                continue
            
            # 检查置信度阈值
            if confidence < policy.min_confidence:
                continue
            
            # 确定目标范围
            target = ""
            if policy.scope == PolicyScope.IP:
                target = context.get("source_ip", "unknown")
            elif policy.scope == PolicyScope.USER:
                target = context.get("user_id", "unknown")
            elif policy.scope == PolicyScope.RESOURCE:
                target = context.get("resource", "unknown")
            
            # 创建决策
            decision = ResponseDecision(
                decision_id=f"decision_{int(time.time())}",
                threat_id=context.get("threat_id", "unknown"),
                threat_level=threat_level,
                actions=policy.actions,
                scope=policy.scope,
                target=target,
                justification=f"自动响应: 威胁等级 {threat_level}, 置信度 {confidence}"
            )
            
            self.decisions.append(decision)
            return decision
        
        # 默认决策
        return ResponseDecision(
            decision_id=f"decision_{int(time.time())}",
            threat_id=context.get("threat_id", "unknown"),
            threat_level=threat_level,
            actions=[ResponseAction.NOTIFY],
            scope=PolicyScope.GLOBAL,
            target="none",
            justification="未匹配到策略，仅通知"
        )
    
    def execute_decision(self, decision: ResponseDecision) -> Dict[str, Any]:
        """执行响应决策"""
        results = []
        
        for action in decision.actions:
            result = self._execute_action(action, decision)
            results.append(result)
        
        decision.executed = True
        
        return {
            "decision_id": decision.decision_id,
            "results": results,
            "executed_at": time.time()
        }
    
    def _execute_action(self, action: ResponseAction, decision: ResponseDecision) -> Dict[str, Any]:
        """执行单个动作"""
        action_handlers = {
            ResponseAction.ALERT: self._action_alert,
            ResponseAction.BLOCK: self._action_block,
            ResponseAction.QUARANTINE: self._action_quarantine,
            ResponseAction.REVOKE_ACCESS: self._action_revoke_access,
            ResponseAction.ROLLBACK: self._action_rollback,
            ResponseAction.NOTIFY: self._action_notify,
            ResponseAction.THROTTLE: self._action_throttle,
            ResponseAction.INVESTIGATE: self._action_investigate
        }
        
        handler = action_handlers.get(action)
        if handler:
            return handler(decision)
        
        return {"action": action.value, "status": "unknown", "message": "Unknown action"}
    
    def _action_alert(self, decision: ResponseDecision) -> Dict[str, Any]:
        """触发警报"""
        return {"action": "alert", "status": "success", "message": f"警报已触发: {decision.justification}"}
    
    def _action_block(self, decision: ResponseDecision) -> Dict[str, Any]:
        """阻止访问"""
        if decision.scope == PolicyScope.IP and decision.target not in self.quarantined_ips:
            self.quarantined_ips.append(decision.target)
        return {"action": "block", "status": "success", "target": decision.target}
    
    def _action_quarantine(self, decision: ResponseDecision) -> Dict[str, Any]:
        """隔离"""
        if decision.target not in self.quarantined_ips:
            self.quarantined_ips.append(decision.target)
        return {"action": "quarantine", "status": "success", "target": decision.target}
    
    def _action_revoke_access(self, decision: ResponseDecision) -> Dict[str, Any]:
        """撤销访问权限"""
        if decision.scope == PolicyScope.USER and decision.target not in self.revoked_users:
            self.revoked_users.append(decision.target)
        return {"action": "revoke_access", "status": "success", "target": decision.target}
    
    def _action_rollback(self, decision: ResponseDecision) -> Dict[str, Any]:
        """回滚操作"""
        return {"action": "rollback", "status": "success", "message": "配置回滚已执行"}
    
    def _action_notify(self, decision: ResponseDecision) -> Dict[str, Any]:
        """发送通知"""
        return {"action": "notify", "status": "success", "message": "安全团队已通知"}
    
    def _action_throttle(self, decision: ResponseDecision) -> Dict[str, Any]:
        """限流"""
        return {"action": "throttle", "status": "success", "target": decision.target}
    
    def _action_investigate(self, decision: ResponseDecision) -> Dict[str, Any]:
        """启动调查"""
        return {"action": "investigate", "status": "success", "message": "调查已启动"}
    
    def release_quarantine(self, ip: str) -> bool:
        """解除隔离"""
        if ip in self.quarantined_ips:
            self.quarantined_ips.remove(ip)
            return True
        return False
    
    def restore_access(self, user_id: str) -> bool:
        """恢复用户访问权限"""
        if user_id in self.revoked_users:
            self.revoked_users.remove(user_id)
            return True
        return False
    
    def get_active_restrictions(self) -> Dict[str, Any]:
        """获取当前限制状态"""
        return {
            "quarantined_ips": self.quarantined_ips,
            "revoked_users": self.revoked_users,
            "total_decisions": len(self.decisions),
            "executed_decisions": sum(1 for d in self.decisions if d.executed)
        }
