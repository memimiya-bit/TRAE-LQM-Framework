"""认知安全治理 - 行为感知层"""
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
import time

class EventType(Enum):
    """事件类型"""
    LOGIN = "login"
    LOGOUT = "logout"
    API_CALL = "api_call"
    DATA_ACCESS = "data_access"
    CONFIG_CHANGE = "config_change"
    SYSTEM_ACCESS = "system_access"
    NETWORK_CONNECTION = "network_connection"
    FILE_OPERATION = "file_operation"

class EventSeverity(Enum):
    """事件严重程度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SecurityEvent:
    """安全事件"""
    event_id: str
    event_type: EventType
    timestamp: float = field(default_factory=lambda: time.time())
    source_ip: str = ""
    user_id: Optional[str] = None
    target_resource: Optional[str] = None
    action: str = ""
    result: str = "success"
    severity: EventSeverity = EventSeverity.LOW
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class BehaviorPattern:
    """行为模式"""
    pattern_id: str
    user_id: str
    patterns: Dict[str, Any] = field(default_factory=dict)
    baseline: Dict[str, Any] = field(default_factory=dict)
    anomaly_score: float = 0.0
    last_updated: float = field(default_factory=lambda: time.time())

class BehaviorPerceptionLayer:
    """行为感知层 - 多维监控与行为建模"""
    
    def __init__(self):
        self.events: List[SecurityEvent] = []
        self.behavior_patterns: Dict[str, BehaviorPattern] = {}
        self.event_counter: Dict[str, int] = {}
    
    def record_event(self, event: SecurityEvent):
        """记录安全事件"""
        self.events.append(event)
        
        # 更新事件计数器
        event_key = f"{event.event_type.value}_{event.source_ip}"
        self.event_counter[event_key] = self.event_counter.get(event_key, 0) + 1
        
        # 更新用户行为模式
        if event.user_id:
            self._update_behavior_pattern(event)
    
    def _update_behavior_pattern(self, event: SecurityEvent):
        """更新用户行为模式"""
        if event.user_id not in self.behavior_patterns:
            self.behavior_patterns[event.user_id] = BehaviorPattern(
                pattern_id=f"pattern_{event.user_id}",
                user_id=event.user_id
            )
        
        pattern = self.behavior_patterns[event.user_id]
        event_hour = time.strftime("%H", time.localtime(event.timestamp))
        
        # 按小时统计事件类型
        if event_hour not in pattern.patterns:
            pattern.patterns[event_hour] = {}
        
        event_type = event.event_type.value
        pattern.patterns[event_hour][event_type] = pattern.patterns[event_hour].get(event_type, 0) + 1
        pattern.last_updated = time.time()
    
    def establish_baseline(self, user_id: str):
        """建立用户行为基线"""
        if user_id not in self.behavior_patterns:
            return
        
        pattern = self.behavior_patterns[user_id]
        
        # 计算各时段平均事件数作为基线
        baseline = {}
        for hour, events in pattern.patterns.items():
            baseline[hour] = {k: v for k, v in events.items()}
        
        pattern.baseline = baseline
    
    def detect_anomaly(self, user_id: str) -> Tuple[float, List[str]]:
        """检测行为异常"""
        if user_id not in self.behavior_patterns:
            return 0.0, []
        
        pattern = self.behavior_patterns[user_id]
        if not pattern.baseline:
            return 0.0, []
        
        anomalies = []
        total_score = 0.0
        count = 0
        
        current_hour = time.strftime("%H")
        
        for event_type, current_count in pattern.patterns.get(current_hour, {}).items():
            baseline_count = pattern.baseline.get(current_hour, {}).get(event_type, 1)
            
            # 计算偏离度
            deviation = abs(current_count - baseline_count) / max(baseline_count, 1)
            
            if deviation > 0.5:  # 超过50%偏离视为异常
                anomalies.append(f"{event_type}: {current_count} vs baseline {baseline_count}")
                total_score += deviation
                count += 1
        
        if count > 0:
            pattern.anomaly_score = total_score / count
        else:
            pattern.anomaly_score = 0.0
        
        return pattern.anomaly_score, anomalies
    
    def get_user_events(self, user_id: str, limit: int = 100) -> List[SecurityEvent]:
        """获取用户事件记录"""
        user_events = [e for e in self.events if e.user_id == user_id]
        return sorted(user_events, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def get_recent_events(self, minutes: int = 10) -> List[SecurityEvent]:
        """获取最近事件"""
        cutoff = time.time() - (minutes * 60)
        return [e for e in self.events if e.timestamp > cutoff]
    
    def get_event_statistics(self, period_hours: int = 24) -> Dict[str, Any]:
        """获取事件统计"""
        cutoff = time.time() - (period_hours * 3600)
        recent_events = [e for e in self.events if e.timestamp > cutoff]
        
        stats = {
            "total_events": len(recent_events),
            "by_type": {},
            "by_severity": {},
            "by_source": {}
        }
        
        for event in recent_events:
            stats["by_type"][event.event_type.value] = stats["by_type"].get(event.event_type.value, 0) + 1
            stats["by_severity"][event.severity.value] = stats["by_severity"].get(event.severity.value, 0) + 1
            stats["by_source"][event.source_ip] = stats["by_source"].get(event.source_ip, 0) + 1
        
        return stats
