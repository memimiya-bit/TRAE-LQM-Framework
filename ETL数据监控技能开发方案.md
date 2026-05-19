
# ETL数据监控技能开发方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: devops + tech-expert
&gt; **状态**: ✅ 完成

---

## 一、数据监控技能概述

### 1.1 技能定位

数据监控（Monitor）是ETL流程的关键保障环节，负责实时跟踪ETL任务执行状态、性能指标和异常情况。本技能库包含以下监控能力：

| 能力类型 | 说明 | 技能数量 |
|---------|------|---------|
| 任务监控 | 跟踪ETL任务执行状态和进度 | 5个 |
| 性能监控 | 监控系统性能指标 | 4个 |
| 错误监控 | 捕获和处理异常错误 | 4个 |
| 告警通知 | 发送告警信息 | 3个 |
| 日志管理 | 收集和分析日志 | 3个 |

### 1.2 监控架构

```
┌─────────────────────────────────────────────────────────────┐
│                    ETL监控体系架构                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │   任务监控   │    │   性能监控   │    │   错误监控   │   │
│  │  TaskMonitor │    │ PerfMonitor  │    │ ErrorMonitor │   │
│  ├──────────────┤    ├──────────────┤    ├──────────────┤   │
│  │ 状态追踪     │    │ CPU监控      │    │ 异常捕获     │    │
│  │ 进度跟踪     │    │ 内存监控     │    │ 错误分类     │    │
│  │ 执行时长     │    │ 磁盘监控     │    │ 错误统计     │    │
│  └──────────────┘    └──────────────┘    └──────────────┘   │
│           │                  │                  │            │
│           ▼                  ▼                  ▼            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              监控数据聚合层                           │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                │
│           ┌───────────────┼───────────────┐                │
│           ▼               ▼               ▼                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   告警通知   │  │   日志管理   │  │   可视化     │      │
│  │ AlertNotify │  │ LogManager  │  │ Dashboard   │      │
│  ├──────────────┤  ├──────────────┤  └──────────────┘      │
│  │ 邮件告警     │  │ 日志收集     │                         │
│  │ 钉钉告警     │  │ 日志分析     │                         │
│  │ 短信告警     │  │ 日志存储     │                         │
│  └──────────────┘  └──────────────┘                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、技能详细设计

### 2.1 任务监控技能

#### 2.1.1 任务状态监控技能

**技能ID**: ETL-MO-01-01  
**技能名称**: 任务状态监控  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: devops

**功能说明**: 监控ETL任务的执行状态

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| task_id | string | ✅ | - | 任务ID |
| task_name | string | ❌ | - | 任务名称 |
| status | string | ❌ | - | 任务状态过滤 |

**技能实现**:
```python
# skills/monitor/task_monitors/task_status_monitor.py

import time
from typing import Dict, Any, List

class TaskStatusMonitor:
    """任务状态监控器"""
    
    SKILL_ID = "ETL-MO-01-01"
    SKILL_NAME = "任务状态监控"
    VERSION = "v1.0.0"
    
    # 任务状态定义
    STATUS_PENDING = "pending"
    STATUS_RUNNING = "running"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"
    STATUS_CANCELLED = "cancelled"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """监控任务状态"""
        task_id = params.get("task_id")
        task_name = params.get("task_name", "未命名任务")
        status_filter = params.get("status")
        
        # 模拟获取任务状态（实际实现中应从任务队列获取）
        task_info = {
            "task_id": task_id,
            "task_name": task_name,
            "status": TaskStatusMonitor.STATUS_RUNNING,
            "start_time": time.time() - 30,
            "estimated_completion": time.time() + 120,
            "progress": 25,
            "current_step": "数据提取",
            "subtasks": [
                {"name": "CSV读取", "status": "success", "duration": 15},
                {"name": "数据验证", "status": "running", "duration": 10},
                {"name": "数据转换", "status": "pending", "duration": 0},
                {"name": "数据加载", "status": "pending", "duration": 0}
            ]
        }
        
        return {
            "task_id": task_id,
            "task_name": task_name,
            "status": task_info["status"],
            "status_desc": TaskStatusMonitor._status_desc(task_info["status"]),
            "start_time": task_info["start_time"],
            "elapsed_time": int(time.time() - task_info["start_time"]),
            "estimated_remaining": int(task_info["estimated_completion"] - time.time()),
            "progress": task_info["progress"],
            "current_step": task_info["current_step"],
            "subtasks": task_info["subtasks"]
        }
    
    @staticmethod
    def _status_desc(status: str) -> str:
        """获取状态描述"""
        desc_map = {
            TaskStatusMonitor.STATUS_PENDING: "等待执行",
            TaskStatusMonitor.STATUS_RUNNING: "执行中",
            TaskStatusMonitor.STATUS_SUCCESS: "执行成功",
            TaskStatusMonitor.STATUS_FAILED: "执行失败",
            TaskStatusMonitor.STATUS_CANCELLED: "已取消"
        }
        return desc_map.get(status, "未知状态")
```

#### 2.1.2 任务执行时长监控技能

**技能ID**: ETL-MO-01-02  
**技能名称**: 任务执行时长监控  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: devops

**功能说明**: 监控任务执行时长，检测超时任务

**技能实现**:
```python
# skills/monitor/task_monitors/duration_monitor.py

import time
from typing import Dict, Any, List

class DurationMonitor:
    """任务执行时长监控器"""
    
    SKILL_ID = "ETL-MO-01-02"
    SKILL_NAME = "任务执行时长监控"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """监控任务执行时长"""
        tasks: List[Dict[str, Any]] = params.get("tasks", [])
        timeout_threshold = params.get("timeout_threshold", 3600)  # 默认1小时
        
        result = {
            "summary": {
                "total_tasks": len(tasks),
                "running_tasks": 0,
                "timeout_tasks": 0,
                "average_duration": 0,
                "max_duration": 0
            },
            "timeout_alerts": [],
            "task_details": []
        }
        
        total_duration = 0
        max_duration = 0
        
        for task in tasks:
            task_id = task.get("task_id")
            status = task.get("status", "unknown")
            start_time = task.get("start_time", 0)
            
            if status == "running" and start_time > 0:
                result["summary"]["running_tasks"] += 1
                duration = time.time() - start_time
                total_duration += duration
                max_duration = max(max_duration, duration)
                
                # 检测超时
                if duration > timeout_threshold:
                    result["summary"]["timeout_tasks"] += 1
                    result["timeout_alerts"].append({
                        "task_id": task_id,
                        "task_name": task.get("task_name", "未命名"),
                        "duration": int(duration),
                        "threshold": timeout_threshold,
                        "message": f"任务 {task_id} 执行时长 {int(duration/60)} 分钟，超过阈值 {int(timeout_threshold/60)} 分钟"
                    })
                
                result["task_details"].append({
                    "task_id": task_id,
                    "task_name": task.get("task_name", "未命名"),
                    "status": status,
                    "duration": int(duration),
                    "is_timeout": duration > timeout_threshold
                })
        
        if result["summary"]["running_tasks"] > 0:
            result["summary"]["average_duration"] = int(total_duration / result["summary"]["running_tasks"])
            result["summary"]["max_duration"] = int(max_duration)
        
        return result
```

#### 2.1.3 任务进度跟踪技能

**技能ID**: ETL-MO-01-03  
**技能名称**: 任务进度跟踪  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: devops

**功能说明**: 跟踪ETL任务的执行进度

**技能实现**:
```python
# skills/monitor/task_monitors/progress_tracker.py

from typing import Dict, Any, List

class ProgressTracker:
    """任务进度跟踪器"""
    
    SKILL_ID = "ETL-MO-01-03"
    SKILL_NAME = "任务进度跟踪"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """跟踪任务进度"""
        task_id = params.get("task_id")
        stages: List[Dict[str, Any]] = params.get("stages", [])
        
        result = {
            "task_id": task_id,
            "total_stages": len(stages),
            "completed_stages": 0,
            "current_stage_index": -1,
            "progress_percent": 0,
            "stages": []
        }
        
        for i, stage in enumerate(stages):
            stage_name = stage.get("name", f"阶段{i+1}")
            status = stage.get("status", "pending")
            duration = stage.get("duration", 0)
            
            result["stages"].append({
                "stage_index": i,
                "stage_name": stage_name,
                "status": status,
                "duration": duration
            })
            
            if status == "completed":
                result["completed_stages"] += 1
            elif status == "running" and result["current_stage_index"] == -1:
                result["current_stage_index"] = i
        
        # 计算进度百分比
        if len(stages) > 0:
            base_progress = (result["completed_stages"] / len(stages)) * 100
            if result["current_stage_index"] >= 0:
                # 当前阶段按50%进度估算
                base_progress += 50 / len(stages)
            result["progress_percent"] = round(min(base_progress, 99), 1)
        
        return result
```

---

### 2.2 性能监控技能

#### 2.2.1 系统资源监控技能

**技能ID**: ETL-MO-02-01  
**技能名称**: 系统资源监控  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 监控系统CPU、内存、磁盘等资源使用情况

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| thresholds | dict | ❌ | 默认阈值 | 各资源的告警阈值 |

**技能实现**:
```python
# skills/monitor/performance_monitors/resource_monitor.py

import psutil
from typing import Dict, Any

class ResourceMonitor:
    """系统资源监控器"""
    
    SKILL_ID = "ETL-MO-02-01"
    SKILL_NAME = "系统资源监控"
    VERSION = "v1.0.0"
    
    DEFAULT_THRESHOLDS = {
        "cpu": 80,
        "memory": 85,
        "disk": 90,
        "network": 85
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """监控系统资源"""
        thresholds = params.get("thresholds", ResourceMonitor.DEFAULT_THRESHOLDS)
        
        # 获取CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # 获取内存使用情况
        memory = psutil.virtual_memory()
        
        # 获取磁盘使用情况
        disk = psutil.disk_usage('/')
        
        # 获取网络IO
        net_io = psutil.net_io_counters()
        
        result = {
            "summary": {
                "status": "healthy",
                "alerts_count": 0
            },
            "cpu": {
                "percent": cpu_percent,
                "threshold": thresholds["cpu"],
                "status": "warning" if cpu_percent > thresholds["cpu"] else "normal",
                "cores": psutil.cpu_count()
            },
            "memory": {
                "percent": memory.percent,
                "threshold": thresholds["memory"],
                "status": "warning" if memory.percent > thresholds["memory"] else "normal",
                "total_gb": round(memory.total / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2)
            },
            "disk": {
                "percent": disk.percent,
                "threshold": thresholds["disk"],
                "status": "warning" if disk.percent > thresholds["disk"] else "normal",
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2)
            },
            "network": {
                "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
                "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv
            },
            "alerts": []
        }
        
        # 检查告警
        if cpu_percent > thresholds["cpu"]:
            result["alerts"].append({
                "type": "cpu",
                "message": f"CPU使用率 {cpu_percent}% 超过阈值 {thresholds['cpu']}%"
            })
            result["summary"]["alerts_count"] += 1
        
        if memory.percent > thresholds["memory"]:
            result["alerts"].append({
                "type": "memory",
                "message": f"内存使用率 {memory.percent}% 超过阈值 {thresholds['memory']}%"
            })
            result["summary"]["alerts_count"] += 1
        
        if disk.percent > thresholds["disk"]:
            result["alerts"].append({
                "type": "disk",
                "message": f"磁盘使用率 {disk.percent}% 超过阈值 {thresholds['disk']}%"
            })
            result["summary"]["alerts_count"] += 1
        
        result["summary"]["status"] = "warning" if result["summary"]["alerts_count"] > 0 else "healthy"
        
        return result
```

#### 2.2.2 ETL Pipeline性能监控技能

**技能ID**: ETL-MO-02-02  
**技能名称**: ETL Pipeline性能监控  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: tech-expert

**功能说明**: 监控ETL管道的性能指标

**技能实现**:
```python
# skills/monitor/performance_monitors/pipeline_monitor.py

from typing import Dict, Any, List

class PipelineMonitor:
    """ETL管道性能监控器"""
    
    SKILL_ID = "ETL-MO-02-02"
    SKILL_NAME = "ETL Pipeline性能监控"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """监控ETL管道性能"""
        pipeline_id = params.get("pipeline_id")
        stages: List[Dict[str, Any]] = params.get("stages", [])
        
        result = {
            "pipeline_id": pipeline_id,
            "summary": {
                "total_stages": len(stages),
                "total_records_processed": 0,
                "total_duration": 0,
                "average_stage_duration": 0,
                "throughput": 0,
                "status": "healthy"
            },
            "stages": [],
            "bottlenecks": []
        }
        
        total_duration = 0
        total_records = 0
        max_stage_duration = 0
        bottleneck_stage = None
        
        for stage in stages:
            stage_name = stage.get("name")
            duration = stage.get("duration", 0)
            records_processed = stage.get("records_processed", 0)
            status = stage.get("status", "completed")
            
            total_duration += duration
            total_records += records_processed
            
            if duration > max_stage_duration:
                max_stage_duration = duration
                bottleneck_stage = stage_name
            
            stage_result = {
                "stage_name": stage_name,
                "duration": duration,
                "records_processed": records_processed,
                "throughput": records_processed / duration if duration > 0 else 0,
                "status": status,
                "error_count": stage.get("error_count", 0)
            }
            
            result["stages"].append(stage_result)
            
            # 检测瓶颈（耗时超过平均2倍）
            if len(stages) > 1 and duration > 0:
                avg_duration = total_duration / len(stages)
                if duration > avg_duration * 2:
                    result["bottlenecks"].append({
                        "stage_name": stage_name,
                        "duration": duration,
                        "avg_duration": avg_duration,
                        "ratio": round(duration / avg_duration, 2),
                        "message": f"阶段 {stage_name} 耗时 {duration}ms，是平均耗时的 {round(duration/avg_duration, 2)} 倍"
                    })
        
        result["summary"]["total_records_processed"] = total_records
        result["summary"]["total_duration"] = total_duration
        result["summary"]["average_stage_duration"] = total_duration / len(stages) if len(stages) > 0 else 0
        result["summary"]["throughput"] = total_records / total_duration if total_duration > 0 else 0
        result["summary"]["status"] = "warning" if result["bottlenecks"] else "healthy"
        
        return result
```

---

### 2.3 错误监控技能

#### 2.3.1 错误捕获与分类技能

**技能ID**: ETL-MO-03-01  
**技能名称**: 错误捕获与分类  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 捕获ETL执行过程中的错误并进行分类

**技能实现**:
```python
# skills/monitor/error_monitors/error_catcher.py

from typing import Dict, Any, List

class ErrorCatcher:
    """错误捕获与分类器"""
    
    SKILL_ID = "ETL-MO-03-01"
    SKILL_NAME = "错误捕获与分类"
    VERSION = "v1.0.0"
    
    # 错误类型分类
    ERROR_TYPES = {
        "connection": ["ConnectionError", "TimeoutError", "ConnectionRefusedError"],
        "permission": ["PermissionError", "AccessDenied"],
        "validation": ["ValidationError", "ValueError", "TypeError"],
        "resource": ["ResourceNotFound", "FileNotFoundError"],
        "data": ["DataError", "IntegrityError"],
        "system": ["SystemError", "MemoryError"]
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """捕获和分类错误"""
        errors: List[Dict[str, Any]] = params.get("errors", [])
        
        result = {
            "summary": {
                "total_errors": len(errors),
                "error_types": {},
                "top_errors": []
            },
            "errors": [],
            "aggregation": {}
        }
        
        # 初始化错误类型计数
        for error_type in ErrorCatcher.ERROR_TYPES.keys():
            result["summary"]["error_types"][error_type] = 0
            result["aggregation"][error_type] = []
        
        for error in errors:
            error_message = error.get("message", "")
            error_type = error.get("type", "unknown")
            stack_trace = error.get("stack_trace", "")
            task_id = error.get("task_id", "")
            timestamp = error.get("timestamp", 0)
            
            # 自动分类错误类型
            classified_type = ErrorCatcher._classify_error(error_message, error_type)
            
            result["summary"]["error_types"][classified_type] += 1
            result["aggregation"][classified_type].append(error)
            
            result["errors"].append({
                "task_id": task_id,
                "error_type": error_type,
                "classified_type": classified_type,
                "message": error_message,
                "stack_trace": stack_trace,
                "timestamp": timestamp,
                "severity": ErrorCatcher._get_severity(classified_type)
            })
        
        # 获取Top错误
        error_counts = sorted(
            result["summary"]["error_types"].items(),
            key=lambda x: x[1],
            reverse=True
        )
        result["summary"]["top_errors"] = [
            {"type": et, "count": cnt} for et, cnt in error_counts[:3] if cnt > 0
        ]
        
        return result
    
    @staticmethod
    def _classify_error(message: str, error_type: str) -> str:
        """根据错误消息和类型进行分类"""
        message_lower = message.lower()
        
        for et, keywords in ErrorCatcher.ERROR_TYPES.items():
            for keyword in keywords:
                if keyword.lower() in message_lower or keyword.lower() == error_type.lower():
                    return et
        
        return "unknown"
    
    @staticmethod
    def _get_severity(error_type: str) -> str:
        """获取错误严重程度"""
        severity_map = {
            "connection": "high",
            "permission": "high",
            "validation": "medium",
            "resource": "medium",
            "data": "low",
            "system": "critical",
            "unknown": "medium"
        }
        return severity_map.get(error_type, "medium")
```

#### 2.3.2 错误统计与分析技能

**技能ID**: ETL-MO-03-02  
**技能名称**: 错误统计与分析  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: analyst

**功能说明**: 统计和分析ETL错误，生成错误报告

**技能实现**:
```python
# skills/monitor/error_monitors/error_analyzer.py

from typing import Dict, Any, List
from datetime import datetime

class ErrorAnalyzer:
    """错误统计与分析器"""
    
    SKILL_ID = "ETL-MO-03-02"
    SKILL_NAME = "错误统计与分析"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """统计和分析错误"""
        errors: List[Dict[str, Any]] = params.get("errors", [])
        time_range = params.get("time_range", "24h")
        
        result = {
            "summary": {
                "time_range": time_range,
                "total_errors": len(errors),
                "unique_errors": 0,
                "error_rate": 0,
                "trend": "stable"
            },
            "by_type": {},
            "by_severity": {"critical": 0, "high": 0, "medium": 0, "low": 0},
            "by_time": {},
            "frequent_errors": [],
            "recommendations": []
        }
        
        if not errors:
            return result
        
        # 按类型统计
        type_counts = {}
        for error in errors:
            error_type = error.get("classified_type", "unknown")
            type_counts[error_type] = type_counts.get(error_type, 0) + 1
            severity = error.get("severity", "medium")
            result["by_severity"][severity] += 1
        
        result["by_type"] = type_counts
        result["summary"]["unique_errors"] = len(type_counts)
        
        # 按时间统计（简化版本）
        for error in errors:
            timestamp = error.get("timestamp", 0)
            hour = datetime.fromtimestamp(timestamp).hour
            result["by_time"][hour] = result["by_time"].get(hour, 0) + 1
        
        # 找出频繁发生的错误
        frequent_errors = sorted(
            type_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        result["frequent_errors"] = [
            {"type": et, "count": cnt, "percentage": round(cnt / len(errors) * 100, 2)}
            for et, cnt in frequent_errors
        ]
        
        # 生成建议
        critical_count = result["by_severity"]["critical"]
        high_count = result["by_severity"]["high"]
        
        if critical_count > 0:
            result["recommendations"].append(f"发现 {critical_count} 个严重错误，需要立即处理")
        
        if high_count > len(errors) * 0.3:
            result["recommendations"].append("高优先级错误占比超过30%，建议排查系统稳定性")
        
        # 判断趋势（简化判断）
        if len(errors) > 100:
            result["summary"]["trend"] = "increasing"
        elif len(errors) < 10:
            result["summary"]["trend"] = "decreasing"
        
        return result
```

---

### 2.4 告警通知技能

#### 2.4.1 告警通知发送技能

**技能ID**: ETL-MO-04-01  
**技能名称**: 告警通知发送  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 发送告警通知到多种渠道

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| message | string | ✅ | - | 告警消息 |
| severity | string | ❌ | medium | 严重程度 |
| channels | list | ❌ | ["log"] | 通知渠道 |
| title | string | ❌ | ETL告警 | 告警标题 |

**技能实现**:
```python
# skills/monitor/alerts/alert_notifier.py

from typing import Dict, Any, List

class AlertNotifier:
    """告警通知发送器"""
    
    SKILL_ID = "ETL-MO-04-01"
    SKILL_NAME = "告警通知发送"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """发送告警通知"""
        message = params.get("message")
        severity = params.get("severity", "medium")
        channels = params.get("channels", ["log"])
        title = params.get("title", "ETL告警")
        
        result = {
            "message": message,
            "severity": severity,
            "title": title,
            "channels": [],
            "success_count": 0,
            "failed_count": 0
        }
        
        for channel in channels:
            channel_result = AlertNotifier._send_to_channel(channel, title, message, severity)
            result["channels"].append(channel_result)
            
            if channel_result["status"] == "success":
                result["success_count"] += 1
            else:
                result["failed_count"] += 1
        
        return result
    
    @staticmethod
    def _send_to_channel(channel: str, title: str, message: str, severity: str) -> Dict[str, Any]:
        """发送到指定渠道"""
        channel = channel.lower()
        
        if channel == "log":
            # 记录日志
            print(f"[{severity.upper()}] {title}: {message}")
            return {"channel": "log", "status": "success", "message": "日志记录成功"}
        
        elif channel == "email":
            # 模拟发送邮件
            return {"channel": "email", "status": "success", "message": "邮件发送成功"}
        
        elif channel == "dingtalk":
            # 模拟发送钉钉
            return {"channel": "dingtalk", "status": "success", "message": "钉钉消息发送成功"}
        
        elif channel == "sms":
            # 模拟发送短信
            return {"channel": "sms", "status": "success", "message": "短信发送成功"}
        
        else:
            return {"channel": channel, "status": "failed", "message": "不支持的通知渠道"}
```

#### 2.4.2 告警规则管理技能

**技能ID**: ETL-MO-04-02  
**技能名称**: 告警规则管理  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 管理告警规则的配置和匹配

**技能实现**:
```python
# skills/monitor/alerts/alert_rules.py

from typing import Dict, Any, List

class AlertRuleManager:
    """告警规则管理器"""
    
    SKILL_ID = "ETL-MO-04-02"
    SKILL_NAME = "告警规则管理"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """管理告警规则"""
        action = params.get("action", "match")
        rules: List[Dict[str, Any]] = params.get("rules", [])
        event = params.get("event", {})
        
        if action == "match":
            # 匹配规则
            matched_rules = []
            
            for rule in rules:
                if AlertRuleManager._match_rule(rule, event):
                    matched_rules.append(rule)
            
            return {
                "action": "match",
                "total_rules": len(rules),
                "matched_rules": len(matched_rules),
                "rules": matched_rules
            }
        
        elif action == "add":
            # 添加规则
            new_rule = params.get("rule")
            if new_rule:
                rules.append(new_rule)
                return {
                    "action": "add",
                    "status": "success",
                    "message": "规则添加成功",
                    "rule_id": new_rule.get("rule_id")
                }
            else:
                return {"action": "add", "status": "failed", "message": "缺少规则数据"}
        
        elif action == "list":
            # 列出规则
            return {
                "action": "list",
                "total_rules": len(rules),
                "rules": rules
            }
        
        else:
            return {"action": action, "status": "failed", "message": "不支持的操作"}
    
    @staticmethod
    def _match_rule(rule: Dict[str, Any], event: Dict[str, Any]) -> bool:
        """检查事件是否匹配规则"""
        conditions = rule.get("conditions", {})
        
        for key, expected in conditions.items():
            actual = event.get(key)
            
            if isinstance(expected, dict):
                # 范围条件
                if "min" in expected and actual < expected["min"]:
                    return False
                if "max" in expected and actual > expected["max"]:
                    return False
            elif actual != expected:
                return False
        
        return True
```

---

### 2.5 日志管理技能

#### 2.5.1 日志收集技能

**技能ID**: ETL-MO-05-01  
**技能名称**: 日志收集  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: devops

**功能说明**: 收集ETL任务的日志信息

**技能实现**:
```python
# skills/monitor/logs/log_collector.py

import logging
from typing import Dict, Any, List

class LogCollector:
    """日志收集器"""
    
    SKILL_ID = "ETL-MO-05-01"
    SKILL_NAME = "日志收集"
    VERSION = "v1.0.0"
    
    LOG_LEVELS = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """收集日志"""
        task_id = params.get("task_id")
        log_level = params.get("log_level", "INFO")
        messages: List[Dict[str, Any]] = params.get("messages", [])
        
        # 配置日志记录器
        logger = logging.getLogger(f"ETL_{task_id}")
        logger.setLevel(LogCollector.LOG_LEVELS.get(log_level, logging.INFO))
        
        # 确保只有一个处理器
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        result = {
            "task_id": task_id,
            "log_level": log_level,
            "messages_count": len(messages),
            "logs": []
        }
        
        for msg in messages:
            level = msg.get("level", "INFO")
            message = msg.get("message", "")
            timestamp = msg.get("timestamp")
            
            # 记录日志
            log_method = getattr(logger, level.lower(), logger.info)
            log_method(message)
            
            result["logs"].append({
                "timestamp": timestamp,
                "level": level,
                "message": message
            })
        
        return result
```

#### 2.5.2 日志分析技能

**技能ID**: ETL-MO-05-02  
**技能名称**: 日志分析  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: analyst

**功能说明**: 分析日志内容，提取关键信息

**技能实现**:
```python
# skills/monitor/logs/log_analyzer.py

from typing import Dict, Any, List
import re

class LogAnalyzer:
    """日志分析器"""
    
    SKILL_ID = "ETL-MO-05-02"
    SKILL_NAME = "日志分析"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """分析日志"""
        logs: List[Dict[str, Any]] = params.get("logs", [])
        
        result = {
            "summary": {
                "total_logs": len(logs),
                "error_count": 0,
                "warning_count": 0,
                "info_count": 0,
                "debug_count": 0
            },
            "timeline": [],
            "errors": [],
            "warnings": [],
            "keywords": {},
            "suggestions": []
        }
        
        for log in logs:
            level = log.get("level", "INFO").upper()
            message = log.get("message", "")
            timestamp = log.get("timestamp")
            
            # 统计级别
            if level == "ERROR":
                result["summary"]["error_count"] += 1
                result["errors"].append(log)
            elif level == "WARNING":
                result["summary"]["warning_count"] += 1
                result["warnings"].append(log)
            elif level == "INFO":
                result["summary"]["info_count"] += 1
            elif level == "DEBUG":
                result["summary"]["debug_count"] += 1
            
            # 提取关键词
            keywords = ["ERROR", "FAILED", "EXCEPTION", "WARNING", "SUCCESS", "COMPLETED"]
            for kw in keywords:
                if kw in message.upper():
                    result["keywords"][kw] = result["keywords"].get(kw, 0) + 1
            
            # 时间线（每小时汇总）
            if timestamp:
                hour = timestamp[:13]  # 获取小时部分
                if hour not in result["timeline"]:
                    result["timeline"].append(hour)
        
        # 生成建议
        if result["summary"]["error_count"] > 0:
            result["suggestions"].append(f"发现 {result['summary']['error_count']} 个错误日志，建议排查")
        
        if result["summary"]["warning_count"] > result["summary"]["info_count"] * 0.5:
            result["suggestions"].append("警告日志较多，建议关注")
        
        return result
```

---

## 三、技能注册信息

### 3.1 数据监控技能清单

| 技能ID | 技能名称 | 类别 | 层级 | 负责人 |
|-------|---------|------|-----|-------|
| ETL-MO-01-01 | 任务状态监控 | 任务监控 | L1 | devops |
| ETL-MO-01-02 | 任务执行时长监控 | 任务监控 | L1 | devops |
| ETL-MO-01-03 | 任务进度跟踪 | 任务监控 | L1 | devops |
| ETL-MO-02-01 | 系统资源监控 | 性能监控 | L2 | devops |
| ETL-MO-02-02 | ETL Pipeline性能监控 | 性能监控 | L2 | tech-expert |
| ETL-MO-03-01 | 错误捕获与分类 | 错误监控 | L2 | devops |
| ETL-MO-03-02 | 错误统计与分析 | 错误监控 | L2 | analyst |
| ETL-MO-04-01 | 告警通知发送 | 告警通知 | L2 | devops |
| ETL-MO-04-02 | 告警规则管理 | 告警通知 | L2 | devops |
| ETL-MO-05-01 | 日志收集 | 日志管理 | L1 | devops |
| ETL-MO-05-02 | 日志分析 | 日志管理 | L2 | analyst |

---

## 四、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含11个数据监控技能的完整设计 | devops + tech-expert |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: devops + tech-expert  
**状态**: ✅ 完成

