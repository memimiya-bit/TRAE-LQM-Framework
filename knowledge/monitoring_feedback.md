# 监控和反馈循环

## 概述

LQM微服务框架的监控和反馈循环机制提供实时监控、告警管理和系统状态跟踪，帮助快速发现和响应问题。

---

## 6.1 实时监控反馈系统

### 核心类图

```mermaid
classDiagram
    class RealTimeMonitor {
        +deque metrics_buffer
        +Dict alert_thresholds
        +List alerts
        +bool is_monitoring
        +record_metrics(Dict)
        +_check_alerts(Dict)
        +_create_alert(str, Dict)
        +_calculate_severity(str, Dict)
        +get_summary() Dict
        +_get_overall_status() str
        +start_monitoring(float)
        +stop_monitoring()
    }
```

### RealTimeMonitor（实时监控器）

```python
from collections import deque
import threading
import time

class RealTimeMonitor:
    """实时监控器"""

    def __init__(self, window_size: int = 100):
        self.metrics_buffer = deque(maxlen=window_size)
        self.alert_thresholds = {
            'latency_p95': 200,
            'error_rate': 0.01,
            'throughput': 1000
        }
        self.alerts = []
        self.is_monitoring = False
        self.monitor_thread = None
```

---

## 6.2 指标记录与告警检查

### record_metrics 方法

```python
def record_metrics(self, metrics: Dict[str, Any]):
    """记录指标"""
    metrics['timestamp'] = datetime.now()
    self.metrics_buffer.append(metrics)

    self._check_alerts(metrics)
```

### _check_alerts 方法

```python
def _check_alerts(self, metrics: Dict[str, Any]):
    """检查告警"""
    if metrics.get('latency_p95', 0) > self.alert_thresholds['latency_p95']:
        self._create_alert('HIGH_LATENCY', metrics)

    if metrics.get('error_rate', 0) > self.alert_thresholds['error_rate']:
        self._create_alert('HIGH_ERROR_RATE', metrics)

    if metrics.get('throughput', 0) < self.alert_thresholds['throughput']:
        self._create_alert('LOW_THROUGHPUT', metrics)
```

### 告警流程

```mermaid
flowchart TD
    A[记录指标] --> B[检查延迟阈值]
    B --> |超过| C[HIGH_LATENCY]
    B --> |正常| D[检查错误率]
    D --> |超过| E[HIGH_ERROR_RATE]
    D --> |正常| F[检查吞吐量]
    F --> |低于| G[LOW_THROUGHPUT]
    C --> H[计算严重程度]
    E --> H
    G --> H
    H --> I[创建告警记录]
```

---

## 6.3 告警严重程度计算

### 告警阈值配置

| 指标 | 阈值 | 说明 |
|------|------|------|
| latency_p95 | 200ms | 95分位延迟上限 |
| error_rate | 0.01 (1%) | 错误率上限 |
| throughput | 1000 req/s | 吞吐量下限 |

### _calculate_severity 方法

```python
def _calculate_severity(self, alert_type: str, metrics: Dict[str, Any]) -> str:
    """计算告警严重程度"""
    if alert_type == 'HIGH_LATENCY':
        ratio = metrics.get('latency_p95', 0) / self.alert_thresholds['latency_p95']
        if ratio > 2:
            return 'CRITICAL'
        elif ratio > 1.5:
            return 'HIGH'
        else:
            return 'MEDIUM'

    elif alert_type == 'HIGH_ERROR_RATE':
        ratio = metrics.get('error_rate', 0) / self.alert_thresholds['error_rate']
        if ratio > 5:
            return 'CRITICAL'
        elif ratio > 2:
            return 'HIGH'
        else:
            return 'MEDIUM'

    return 'LOW'
```

### 严重程度判定

| 告警类型 | CRITICAL | HIGH | MEDIUM | LOW |
|----------|----------|------|--------|-----|
| HIGH_LATENCY | ratio > 2x | ratio > 1.5x | 其他 | - |
| HIGH_ERROR_RATE | ratio > 5x | ratio > 2x | 其他 | - |
| LOW_THROUGHPUT | - | - | - | 默认 |

---

## 6.4 监控摘要

### get_summary 方法

```python
def get_summary(self) -> Dict[str, Any]:
    """获取监控摘要"""
    if not self.metrics_buffer:
        return {'status': 'NO_DATA'}

    recent_metrics = list(self.metrics_buffer)[-10:]

    return {
        'total_records': len(self.metrics_buffer),
        'avg_latency': sum(m.get('latency', 0) for m in recent_metrics) / len(recent_metrics),
        'avg_error_rate': sum(m.get('error_rate', 0) for m in recent_metrics) / len(recent_metrics),
        'avg_throughput': sum(m.get('throughput', 0) for m in recent_metrics) / len(recent_metrics),
        'active_alerts': len([a for a in self.alerts if self._is_recent(a)]),
        'status': self._get_overall_status()
    }
```

### _get_overall_status 方法

```python
def _get_overall_status(self) -> str:
    """获取整体状态"""
    recent_alerts = [a for a in self.alerts if self._is_recent(a)]

    if any(a['severity'] == 'CRITICAL' for a in recent_alerts):
        return 'CRITICAL'
    elif any(a['severity'] == 'HIGH' for a in recent_alerts):
        return 'WARNING'
    else:
        return 'HEALTHY'
```

### 系统状态判定

```mermaid
stateDiagram-v2
    [*] --> HEALTHY
    HEALTHY --> WARNING: HIGH告警
    HEALTHY --> CRITICAL: CRITICAL告警
    WARNING --> CRITICAL: CRITICAL告警
    CRITICAL --> HEALTHY: 无告警5分钟
    WARNING --> HEALTHY: 无告警5分钟
```

---

## 6.5 持续监控

### start_monitoring 方法

```python
def start_monitoring(self, interval: float = 1.0):
    """启动持续监控"""
    self.is_monitoring = True

    def monitoring_loop():
        while self.is_monitoring:
            summary = self.get_summary()
            if summary['status'] != 'NO_DATA':
                print(f"[{datetime.now()}] Status: {summary['status']}")
            time.sleep(interval)

    self.monitor_thread = threading.Thread(target=monitoring_loop, daemon=True)
    self.monitor_thread.start()

def stop_monitoring(self):
    """停止监控"""
    self.is_monitoring = False
    if self.monitor_thread:
        self.monitor_thread.join(timeout=2.0)
```

---

## 6.6 使用示例

### 基础监控

```python
from monitor import RealTimeMonitor

monitor = RealTimeMonitor(window_size=100)

# 记录正常指标
monitor.record_metrics({
    'latency': 50,
    'latency_p95': 120,
    'error_rate': 0.001,
    'throughput': 1500
})

# 记录异常指标
monitor.record_metrics({
    'latency': 200,
    'latency_p95': 450,  # 超过阈值
    'error_rate': 0.005,
    'throughput': 800
})

# 获取监控摘要
summary = monitor.get_summary()
print(f"Status: {summary['status']}")
print(f"Avg Latency: {summary['avg_latency']}")
print(f"Active Alerts: {summary['active_alerts']}")
```

### 启动持续监控

```python
monitor = RealTimeMonitor()

# 启动持续监控（每秒输出状态）
monitor.start_monitoring(interval=1.0)

# 模拟持续记录指标
for i in range(100):
    monitor.record_metrics({
        'latency': 50 + i,
        'latency_p95': 100 + i * 2,
        'error_rate': 0.001 * i,
        'throughput': 1000 - i * 5
    })
    time.sleep(0.5)

# 停止监控
monitor.stop_monitoring()
```

---

## 6.7 与知识库的集成

```python
from knowledge import ExperienceCollector, KnowledgeRepository

class MonitoredKnowledgeSystem:
    """带监控的知识系统"""

    def __init__(self):
        self.knowledge_repo = KnowledgeRepository()
        self.collector = ExperienceCollector(self.knowledge_repo)
        self.monitor = RealTimeMonitor()

    def execute_with_monitoring(self, skill_name: str, context: Dict):
        """带监控的执行"""
        start_time = time.time()

        try:
            result = self._execute_skill(skill_name, context)
            latency = time.time() - start_time

            self.monitor.record_metrics({
                'latency': latency * 1000,
                'latency_p95': latency * 1000,
                'error_rate': 0.0,
                'throughput': 1.0 / latency if latency > 0 else 0
            })

            self.collector.record_success(skill_name, context, result)
            return result

        except Exception as e:
            latency = time.time() - start_time

            self.monitor.record_metrics({
                'latency': latency * 1000,
                'latency_p95': latency * 1000,
                'error_rate': 1.0,
                'throughput': 0
            })

            self.collector.record_failure(skill_name, context, [str(e)])
            raise
```

---

## 总结

| 功能 | 描述 |
|------|------|
| 指标缓冲 | 使用deque限制窗口大小，自动淘汰旧数据 |
| 告警检查 | 实时检查延迟、错误率、吞吐量阈值 |
| 严重程度 | 根据超标比例自动判定CRITICAL/HIGH/MEDIUM/LOW |
| 状态汇总 | 计算最近N条指标的平均值和系统整体状态 |
| 持续监控 | 后台线程定期输出状态摘要 |
| 知识集成 | 可与ExperienceCollector集成实现自动经验记录 |
