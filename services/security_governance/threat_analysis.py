"""认知安全治理 - 威胁分析引擎"""
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
import time
from collections import defaultdict

class ThreatLevel(Enum):
    """威胁等级"""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatCategory(Enum):
    """威胁类别"""
    AUTHENTICATION = "authentication"
    ACCESS_CONTROL = "access_control"
    DATA_EXFILTRATION = "data_exfiltration"
    MALWARE = "malware"
    INJECTION = "injection"
    DENIAL_OF_SERVICE = "denial_of_service"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    CONFIG_VIOLATION = "config_violation"

@dataclass
class ThreatIntelligence:
    """威胁情报"""
    threat_id: str
    category: ThreatCategory
    description: str
    indicators: List[str]
    severity: ThreatLevel
    confidence: float = 0.8
    last_updated: float = field(default_factory=lambda: time.time())

@dataclass
class AnomalyDetectionResult:
    """异常检测结果"""
    anomaly_id: str
    event_id: str
    user_id: Optional[str]
    score: float
    patterns: List[str]
    threat_category: Optional[ThreatCategory]
    suggested_action: str
    timestamp: float = field(default_factory=lambda: time.time())

class ThreatAnalysisEngine:
    """威胁分析引擎 - 异常检测与威胁分析"""
    
    def __init__(self):
        self.threat_intelligence: List[ThreatIntelligence] = []
        self.anomaly_results: List[AnomalyDetectionResult] = []
        self.graph_patterns: Dict[str, List[str]] = {}
    
    def load_threat_intelligence(self, intelligence: List[ThreatIntelligence]):
        """加载威胁情报"""
        self.threat_intelligence.extend(intelligence)
    
    def detect_graph_pattern_anomaly(self, events: List[Any]) -> List[AnomalyDetectionResult]:
        """检测图模式异常"""
        results = []
        
        # 构建事件图
        event_graph = self._build_event_graph(events)
        
        # 检测异常模式
        for pattern, related_events in event_graph.items():
            if len(related_events) > 5:  # 超过5个关联事件视为异常
                anomaly = self._create_anomaly_result(
                    event_id=related_events[0].event_id,
                    user_id=related_events[0].user_id,
                    score=0.7 + len(related_events) * 0.05,
                    patterns=[pattern],
                    threat_category=ThreatCategory.DATA_EXFILTRATION
                )
                results.append(anomaly)
        
        return results
    
    def _build_event_graph(self, events: List[Any]) -> Dict[str, List[Any]]:
        """构建事件关联图"""
        graph = defaultdict(list)
        
        for event in events:
            # 按源IP分组
            graph[f"ip_{event.source_ip}"].append(event)
            
            # 按用户分组
            if event.user_id:
                graph[f"user_{event.user_id}"].append(event)
            
            # 按目标资源分组
            if event.target_resource:
                graph[f"resource_{event.target_resource}"].append(event)
            
            # 按事件类型分组
            graph[f"type_{event.event_type.value}"].append(event)
        
        return dict(graph)
    
    def analyze_zero_day_threat(self, events: List[Any]) -> ThreatLevel:
        """预测零日攻击风险"""
        unusual_patterns = []
        
        for event in events:
            # 检测异常行为模式
            if event.event_type.value == "api_call":
                if event.metadata.get("unusual_endpoint"):
                    unusual_patterns.append("unusual_api_endpoint")
            
            if event.event_type.value == "data_access":
                if event.metadata.get("large_transfer"):
                    unusual_patterns.append("large_data_transfer")
            
            if event.event_type.value == "config_change":
                if event.metadata.get("sensitive_config"):
                    unusual_patterns.append("sensitive_config_change")
        
        if len(unusual_patterns) >= 3:
            return ThreatLevel.CRITICAL
        elif len(unusual_patterns) >= 2:
            return ThreatLevel.HIGH
        elif len(unusual_patterns) >= 1:
            return ThreatLevel.MEDIUM
        
        return ThreatLevel.NONE
    
    def calculate_risk_score(self, user_id: str, events: List[Any]) -> Tuple[float, ThreatLevel]:
        """计算上下文风险评分"""
        score = 0.0
        factors = []
        
        for event in events:
            # 基于事件严重程度评分
            severity_weights = {
                "low": 0.1,
                "medium": 0.3,
                "high": 0.6,
                "critical": 1.0
            }
            score += severity_weights.get(event.severity.value, 0) * 0.5
            
            # 基于异常检测评分
            if hasattr(event, 'anomaly_score') and event.anomaly_score > 0.5:
                score += event.anomaly_score * 0.3
            
            # 基于威胁情报匹配评分
            for intel in self.threat_intelligence:
                if any(indicator in str(event.metadata) for indicator in intel.indicators):
                    score += intel.confidence * 0.2
                    factors.append(f"matched_intel_{intel.threat_id}")
        
        # 确定威胁等级
        if score >= 0.8:
            level = ThreatLevel.CRITICAL
        elif score >= 0.6:
            level = ThreatLevel.HIGH
        elif score >= 0.4:
            level = ThreatLevel.MEDIUM
        elif score >= 0.2:
            level = ThreatLevel.LOW
        else:
            level = ThreatLevel.NONE
        
        return min(score, 1.0), level
    
    def _create_anomaly_result(self, event_id: str, user_id: Optional[str], 
                              score: float, patterns: List[str], 
                              threat_category: ThreatCategory) -> AnomalyDetectionResult:
        """创建异常检测结果"""
        actions = {
            ThreatCategory.AUTHENTICATION: "验证用户身份，考虑多因素认证",
            ThreatCategory.DATA_EXFILTRATION: "监控数据流出，考虑临时隔离",
            ThreatCategory.PRIVILEGE_ESCALATION: "审查权限变更，考虑权限回滚",
            ThreatCategory.CONFIG_VIOLATION: "检查配置变更，考虑恢复配置"
        }
        
        return AnomalyDetectionResult(
            anomaly_id=f"anomaly_{int(time.time())}",
            event_id=event_id,
            user_id=user_id,
            score=min(score, 1.0),
            patterns=patterns,
            threat_category=threat_category,
            suggested_action=actions.get(threat_category, "继续监控")
        )
    
    def get_active_threats(self) -> List[Dict[str, Any]]:
        """获取活跃威胁列表"""
        active = []
        for anomaly in self.anomaly_results:
            if anomaly.score > 0.5:
                active.append({
                    "anomaly_id": anomaly.anomaly_id,
                    "score": anomaly.score,
                    "category": anomaly.threat_category.value if anomaly.threat_category else "unknown",
                    "action": anomaly.suggested_action,
                    "timestamp": anomaly.timestamp
                })
        return active
