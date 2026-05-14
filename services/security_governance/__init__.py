"""认知安全治理主模块"""
from typing import Dict, Any, Optional, List
from .behavior_perception import BehaviorPerceptionLayer, SecurityEvent, EventType, EventSeverity
from .threat_analysis import ThreatAnalysisEngine, ThreatLevel, ThreatCategory, ThreatIntelligence
from .response_engine import AutonomousResponseEngine, ResponseAction, SecurityPolicy, PolicyScope
import time

class CognitiveSecurityGovernance:
    """认知安全治理 - 整合行为感知、威胁分析、自主响应"""
    
    def __init__(self):
        self.perception = BehaviorPerceptionLayer()
        self.threat_engine = ThreatAnalysisEngine()
        self.response_engine = AutonomousResponseEngine()
        
        # 初始化默认策略
        self.response_engine.set_default_policies()
        
        # 加载基础威胁情报
        self._load_default_intelligence()
    
    def _load_default_intelligence(self):
        """加载默认威胁情报"""
        default_intel = [
            ThreatIntelligence(
                threat_id="intel_001",
                category=ThreatCategory.AUTHENTICATION,
                description="暴力破解攻击模式",
                indicators=["multiple_failed_logins", "rapid_login_attempts", "brute_force"],
                severity=ThreatLevel.HIGH,
                confidence=0.9
            ),
            ThreatIntelligence(
                threat_id="intel_002",
                category=ThreatCategory.DATA_EXFILTRATION,
                description="数据泄露模式",
                indicators=["large_download", "unusual_data_transfer", "data_export"],
                severity=ThreatLevel.CRITICAL,
                confidence=0.85
            ),
            ThreatIntelligence(
                threat_id="intel_003",
                category=ThreatCategory.PRIVILEGE_ESCALATION,
                description="权限提升攻击",
                indicators=["privilege_change", "admin_role_assignment", "sudo_access"],
                severity=ThreatLevel.HIGH,
                confidence=0.8
            ),
            ThreatIntelligence(
                threat_id="intel_004",
                category=ThreatCategory.CONFIG_VIOLATION,
                description="配置篡改",
                indicators=["config_modification", "setting_change", "sensitive_config"],
                severity=ThreatLevel.MEDIUM,
                confidence=0.75
            )
        ]
        self.threat_engine.load_threat_intelligence(default_intel)
    
    def process_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理安全事件"""
        # 创建安全事件
        event = SecurityEvent(
            event_id=event_data.get("event_id", f"event_{int(time.time())}"),
            event_type=EventType(event_data.get("event_type", "api_call")),
            source_ip=event_data.get("source_ip", ""),
            user_id=event_data.get("user_id"),
            target_resource=event_data.get("target_resource"),
            action=event_data.get("action", ""),
            result=event_data.get("result", "success"),
            severity=EventSeverity(event_data.get("severity", "low")),
            metadata=event_data.get("metadata", {})
        )
        
        # 记录事件
        self.perception.record_event(event)
        
        # 检测异常
        anomaly_score, anomalies = 0.0, []
        if event.user_id:
            anomaly_score, anomalies = self.perception.detect_anomaly(event.user_id)
        
        # 评估威胁
        risk_score, threat_level = self.threat_engine.calculate_risk_score(
            event.user_id, [event]
        )
        
        # 如果威胁等级达到阈值，触发响应
        response_result = None
        if threat_level.value != "none" and risk_score > 0.4:
            decision = self.response_engine.evaluate_policies(
                threat_level=threat_level.value,
                confidence=risk_score,
                context={
                    "source_ip": event.source_ip,
                    "user_id": event.user_id,
                    "threat_id": f"threat_{event.event_id}"
                }
            )
            response_result = self.response_engine.execute_decision(decision)
        
        return {
            "event_id": event.event_id,
            "anomaly_score": anomaly_score,
            "anomalies": anomalies,
            "risk_score": risk_score,
            "threat_level": threat_level.value,
            "response": response_result
        }
    
    def analyze_recent_activity(self, minutes: int = 30) -> Dict[str, Any]:
        """分析最近活动"""
        events = self.perception.get_recent_events(minutes)
        
        # 检测图模式异常
        anomalies = self.threat_engine.detect_graph_pattern_anomaly(events)
        
        # 预测零日攻击风险
        zero_day_risk = self.threat_engine.analyze_zero_day_threat(events)
        
        # 获取事件统计
        stats = self.perception.get_event_statistics()
        
        # 获取活跃威胁
        active_threats = self.threat_engine.get_active_threats()
        
        return {
            "event_count": len(events),
            "anomaly_count": len(anomalies),
            "zero_day_risk": zero_day_risk.value,
            "statistics": stats,
            "active_threats": active_threats
        }
    
    def establish_user_baseline(self, user_id: str):
        """建立用户行为基线"""
        self.perception.establish_baseline(user_id)
    
    def get_user_security_profile(self, user_id: str) -> Dict[str, Any]:
        """获取用户安全档案"""
        events = self.perception.get_user_events(user_id)
        anomaly_score, anomalies = self.perception.detect_anomaly(user_id)
        
        return {
            "user_id": user_id,
            "event_count": len(events),
            "anomaly_score": anomaly_score,
            "anomalies": anomalies,
            "patterns": self.perception.behavior_patterns.get(user_id, {}).patterns
        }
    
    def get_security_overview(self) -> Dict[str, Any]:
        """获取安全概览"""
        restrictions = self.response_engine.get_active_restrictions()
        recent_events = self.perception.get_recent_events(60)
        stats = self.perception.get_event_statistics()
        active_threats = self.threat_engine.get_active_threats()
        
        return {
            "total_events": len(recent_events),
            "active_threats": len(active_threats),
            "quarantined_ips": len(restrictions["quarantined_ips"]),
            "revoked_users": len(restrictions["revoked_users"]),
            "statistics": stats,
            "threat_summary": {t["category"]: t["score"] for t in active_threats}
        }
    
    def add_custom_policy(self, policy_config: Dict[str, Any]):
        """添加自定义策略"""
        policy = SecurityPolicy(
            policy_id=policy_config.get("policy_id"),
            threat_level=policy_config.get("threat_level"),
            min_confidence=policy_config.get("min_confidence", 0.5),
            actions=[ResponseAction(a) for a in policy_config.get("actions", [])],
            scope=PolicyScope(policy_config.get("scope", "global")),
            enabled=policy_config.get("enabled", True),
            priority=policy_config.get("priority", 1)
        )
        self.response_engine.load_policy(policy)
    
    def release_restriction(self, target_type: str, target: str) -> bool:
        """解除限制"""
        if target_type == "ip":
            return self.response_engine.release_quarantine(target)
        elif target_type == "user":
            return self.response_engine.restore_access(target)
        return False
