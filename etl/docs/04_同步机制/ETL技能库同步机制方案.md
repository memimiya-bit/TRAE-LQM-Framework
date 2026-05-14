
# ETL技能库同步机制方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: devops + skill-manager
&gt; **状态**: ✅ 完成

---

## 一、概述

### 1.1 技能库架构

本系统包含4个技能库，构成完整的技能管理体系：

| 技能库名称 | 层级定位 | 主要内容 | 存储层 |
|-----------|---------|---------|-------|
| **Skill_Library** | Agent角色层 | 19个Agent角色定义、权限配置 | 热层(D:) |
| **RJK_SKILL** | 技能知识层 | T1-T45流水线、技能树、业务规则 | 温层(E:) |
| **3_统一技能库** | 技术实现层 | 核心算法、工具函数、代码实现 | 温层(E:) |
| **RJK_SKILL_ARCHIVED** | 归档历史层 | 历史版本、经验沉淀、文档归档 | 冷层(F:) |

### 1.2 同步架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           技能库同步中心                                    │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                    同步协调器 (Sync Coordinator)                      │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │  │
│  │  │  任务调度器  │→│  数据转换器  │→│  冲突解决器  │               │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘               │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                           ▲        │        ▼                            │
│                    ┌──────┴───────┐│┌───────────────┐                    │
│                    │              │││               │                    │
│  ┌─────────────┐   │  Skill_     │││   RJK_SKILL   │   ┌─────────────┐  │
│  │ 热层 (D:)   │◄─►│  Library    │◄┼►               │◄─►│ 温层 (E:)   │  │
│  │ Agent角色   │   │  (角色层)    │││  (知识层)      │   │ 技术实现    │  │
│  └─────────────┘   └──────────────┘│└───────────────┘   └──────┬──────┘  │
│                                   │                    ┌───────┴───────┐  │
│                                   ▼                    │ 3_统一技能库  │  │
│                         ┌───────────────────┐          │  (技术层)     │  │
│                         │ RJK_SKILL_ARCHIVED│          └───────────────┘  │
│                         │    (归档层)       │                            │
│                         └────────┬──────────┘                            │
│                                  ▼                                       │
│                         ┌───────────────────┐                            │
│                         │   冷层 (F:)       │                            │
│                         │  长期归档存储     │                            │
│                         └───────────────────┘                            │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 二、同步策略设计

### 2.1 同步方向与频率

| 源库 | 目标库 | 同步方向 | 同步频率 | 数据类型 |
|-----|-------|---------|---------|---------|
| Skill_Library | RJK_SKILL | 双向 | 实时 | 角色-技能映射 |
| Skill_Library | 3_统一技能库 | 单向 | 每5分钟 | 权限配置 |
| RJK_SKILL | 3_统一技能库 | 单向 | 每10分钟 | 技能定义 |
| RJK_SKILL | RJK_SKILL_ARCHIVED | 单向 | 每日23:00 | 历史快照 |
| 3_统一技能库 | RJK_SKILL_ARCHIVED | 单向 | 每日23:30 | 代码归档 |
| RJK_SKILL_ARCHIVED | Skill_Library | 单向 | 按需 | 历史查询 |

### 2.2 同步优先级

| 优先级 | 同步任务 | 超时时间 | 重试次数 |
|-------|---------|---------|---------|
| P0 | Skill_Library ↔ RJK_SKILL | 30秒 | 3 |
| P1 | RJK_SKILL → 3_统一技能库 | 60秒 | 2 |
| P2 | 3_统一技能库 → RJK_SKILL_ARCHIVED | 300秒 | 1 |
| P3 | RJK_SKILL_ARCHIVED → Skill_Library | 600秒 | 1 |

---

## 三、同步机制实现

### 3.1 同步中心组件

#### 3.1.1 任务调度器 (TaskScheduler)

```python
# task_scheduler.py

import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Callable, Optional

class TaskScheduler:
    """同步任务调度器"""
    
    def __init__(self):
        self.tasks: Dict[str, dict] = {}
        self.running = True
    
    def add_task(
        self,
        task_id: str,
        func: Callable,
        interval: int = 60,  # 秒
        initial_delay: int = 0,
        args: tuple = (),
        kwargs: dict = {}
    ):
        """添加定时任务"""
        self.tasks[task_id] = {
            'func': func,
            'interval': interval,
            'next_run': datetime.now() + timedelta(seconds=initial_delay),
            'args': args,
            'kwargs': kwargs
        }
    
    def remove_task(self, task_id: str):
        """移除任务"""
        if task_id in self.tasks:
            del self.tasks[task_id]
    
    def start(self):
        """启动调度器"""
        thread = threading.Thread(target=self._run, daemon=True)
        thread.start()
    
    def _run(self):
        """调度循环"""
        while self.running:
            now = datetime.now()
            for task_id, task in list(self.tasks.items()):
                if now >= task['next_run']:
                    try:
                        task['func'](*task['args'], **task['kwargs'])
                        task['next_run'] = now + timedelta(seconds=task['interval'])
                    except Exception as e:
                        print(f"任务 {task_id} 执行失败: {e}")
                        task['next_run'] = now + timedelta(seconds=task['interval'])
            time.sleep(1)
    
    def stop(self):
        """停止调度器"""
        self.running = False
```

#### 3.1.2 数据转换器 (DataConverter)

```python
# data_converter.py

import json
from typing import Dict, Any

class DataConverter:
    """技能库数据格式转换器"""
    
    # 字段映射表
    FIELD_MAPPINGS = {
        'Skill_Library': {
            'role_id': 'agent_id',
            'role_name': 'agent_name',
            'permissions': 'auth_level',
            'description': 'desc'
        },
        'RJK_SKILL': {
            'skill_code': 'skill_id',
            'skill_name': 'name',
            'skill_type': 'category',
            'skill_desc': 'description'
        },
        '3_统一技能库': {
            'func_id': 'skill_id',
            'func_name': 'name',
            'func_body': 'implementation',
            'params': 'inputs'
        },
        'RJK_SKILL_ARCHIVED': {
            'archive_id': 'id',
            'original_id': 'source_id',
            'archive_time': 'created_at',
            'archive_data': 'data'
        }
    }
    
    @staticmethod
    def convert(source_data: Dict[str, Any], source_type: str, target_type: str) -> Dict[str, Any]:
        """转换数据格式"""
        if source_type not in DataConverter.FIELD_MAPPINGS:
            raise ValueError(f"未知的源类型: {source_type}")
        
        if target_type not in DataConverter.FIELD_MAPPINGS:
            raise ValueError(f"未知的目标类型: {target_type}")
        
        mapping = DataConverter.FIELD_MAPPINGS[source_type]
        result = {}
        
        for source_field, target_field in mapping.items():
            if source_field in source_data:
                result[target_field] = source_data[source_field]
        
        # 添加元数据
        result['_converted_from'] = source_type
        result['_converted_at'] = datetime.now().isoformat()
        
        return result
    
    @staticmethod
    def validate_format(data: Dict[str, Any], library_type: str) -> bool:
        """验证数据格式"""
        required_fields = {
            'Skill_Library': ['role_id', 'role_name', 'permissions'],
            'RJK_SKILL': ['skill_code', 'skill_name', 'skill_type'],
            '3_统一技能库': ['func_id', 'func_name', 'func_body'],
            'RJK_SKILL_ARCHIVED': ['archive_id', 'original_id', 'archive_data']
        }
        
        if library_type not in required_fields:
            return False
        
        for field in required_fields[library_type]:
            if field not in data:
                return False
        
        return True
    
    @staticmethod
    def normalize_version(version_str: str) -> str:
        """标准化版本号格式"""
        if version_str.startswith('v'):
            return version_str
        return f"v{version_str}"
```

#### 3.1.3 冲突解决器 (ConflictResolver)

```python
# conflict_resolver.py

from datetime import datetime
from typing import Dict, Any, Optional

class ConflictResolver:
    """同步冲突解决器"""
    
    RESOLUTION_STRATEGIES = ['latest', 'source', 'target', 'manual']
    
    def __init__(self, strategy: str = 'latest'):
        if strategy not in ConflictResolver.RESOLUTION_STRATEGIES:
            raise ValueError(f"无效的解决策略: {strategy}")
        self.strategy = strategy
    
    def resolve(
        self,
        source_data: Dict[str, Any],
        target_data: Dict[str, Any],
        field: str = 'updated_at'
    ) -> Dict[str, Any]:
        """解决冲突"""
        if self.strategy == 'latest':
            return self._resolve_by_timestamp(source_data, target_data, field)
        elif self.strategy == 'source':
            return source_data
        elif self.strategy == 'target':
            return target_data
        elif self.strategy == 'manual':
            return self._resolve_manually(source_data, target_data)
    
    def _resolve_by_timestamp(
        self,
        source_data: Dict[str, Any],
        target_data: Dict[str, Any],
        field: str
    ) -> Dict[str, Any]:
        """基于时间戳解决"""
        source_time = source_data.get(field, '')
        target_time = target_data.get(field, '')
        
        if not source_time or not target_time:
            return source_data if source_time else target_data
        
        try:
            source_dt = datetime.fromisoformat(source_time)
            target_dt = datetime.fromisoformat(target_time)
            return source_data if source_dt > target_dt else target_data
        except ValueError:
            return source_data
    
    def _resolve_manually(
        self,
        source_data: Dict[str, Any],
        target_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """手动解决（记录冲突事件）"""
        conflict_event = {
            'timestamp': datetime.now().isoformat(),
            'source_data': source_data,
            'target_data': target_data,
            'status': 'pending'
        }
        
        # 记录到冲突日志
        self._log_conflict(conflict_event)
        
        # 默认返回源数据
        return source_data
    
    def _log_conflict(self, event: Dict[str, Any]):
        """记录冲突日志"""
        with open('conflict_log.json', 'a', encoding='utf-8') as f:
            f.write(json.dumps(event, ensure_ascii=False) + '\n')
    
    def set_strategy(self, strategy: str):
        """设置解决策略"""
        if strategy in ConflictResolver.RESOLUTION_STRATEGIES:
            self.strategy = strategy
        else:
            raise ValueError(f"无效的解决策略: {strategy}")
```

### 3.2 同步客户端

```python
# sync_client.py

import requests
import json
from typing import Dict, Any, Optional
from datetime import datetime

class SyncClient:
    """技能库同步客户端"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        if api_key:
            self.session.headers['X-API-Key'] = api_key
    
    def fetch_skills(self, library: str, last_sync: Optional[str] = None) -> Dict[str, Any]:
        """获取技能列表"""
        params = {'library': library}
        if last_sync:
            params['since'] = last_sync
        
        try:
            response = self.session.get(f"{self.base_url}/api/v1/skills", params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取技能失败: {e}")
            return {'code': -1, 'message': str(e), 'data': []}
    
    def push_skill(self, skill_data: Dict[str, Any], library: str) -> Dict[str, Any]:
        """推送技能数据"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/skills",
                json={'data': skill_data, 'library': library}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"推送技能失败: {e}")
            return {'code': -1, 'message': str(e)}
    
    def update_skill(self, skill_id: str, skill_data: Dict[str, Any], library: str) -> Dict[str, Any]:
        """更新技能数据"""
        try:
            response = self.session.put(
                f"{self.base_url}/api/v1/skills/{skill_id}",
                json={'data': skill_data, 'library': library}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"更新技能失败: {e}")
            return {'code': -1, 'message': str(e)}
    
    def delete_skill(self, skill_id: str, library: str) -> Dict[str, Any]:
        """删除技能"""
        try:
            response = self.session.delete(
                f"{self.base_url}/api/v1/skills/{skill_id}",
                params={'library': library}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"删除技能失败: {e}")
            return {'code': -1, 'message': str(e)}
    
    def get_sync_status(self) -> Dict[str, Any]:
        """获取同步状态"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/sync/status")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取同步状态失败: {e}")
            return {'code': -1, 'message': str(e)}
```

### 3.3 同步工作流

```python
# sync_workflow.py

from task_scheduler import TaskScheduler
from data_converter import DataConverter
from conflict_resolver import ConflictResolver
from sync_client import SyncClient
from typing import Dict, Any

class SyncWorkflow:
    """同步工作流管理器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.scheduler = TaskScheduler()
        self.converter = DataConverter()
        self.resolver = ConflictResolver(strategy=config.get('conflict_strategy', 'latest'))
        self.clients = {}
        
        # 初始化同步客户端
        for library, settings in config.get('libraries', {}).items():
            self.clients[library] = SyncClient(
                base_url=settings['url'],
                api_key=settings.get('api_key')
            )
        
        # 注册同步任务
        self._register_tasks()
    
    def _register_tasks(self):
        """注册同步任务"""
        # Skill_Library ↔ RJK_SKILL 双向同步（实时）
        self.scheduler.add_task(
            'sync_skill_lib_to_rjk',
            self.sync_skill_library_to_rjk,
            interval=300  # 5分钟
        )
        self.scheduler.add_task(
            'sync_rjk_to_skill_lib',
            self.sync_rjk_to_skill_library,
            interval=300
        )
        
        # RJK_SKILL → 3_统一技能库
        self.scheduler.add_task(
            'sync_rjk_to_unified',
            self.sync_rjk_to_unified,
            interval=600  # 10分钟
        )
        
        # RJK_SKILL → RJK_SKILL_ARCHIVED（每日23:00）
        self.scheduler.add_task(
            'sync_rjk_to_archive',
            self.sync_rjk_to_archive,
            interval=86400,  # 24小时
            initial_delay=self._calculate_delay('23:00')
        )
        
        # 3_统一技能库 → RJK_SKILL_ARCHIVED（每日23:30）
        self.scheduler.add_task(
            'sync_unified_to_archive',
            self.sync_unified_to_archive,
            interval=86400,
            initial_delay=self._calculate_delay('23:30')
        )
    
    def _calculate_delay(self, target_time: str) -> int:
        """计算到目标时间的延迟（秒）"""
        from datetime import datetime, timedelta
        
        now = datetime.now()
        target = datetime.strptime(target_time, '%H:%M').replace(
            year=now.year, month=now.month, day=now.day
        )
        
        if target < now:
            target += timedelta(days=1)
        
        return int((target - now).total_seconds())
    
    def sync_skill_library_to_rjk(self):
        """Skill_Library → RJK_SKILL 同步"""
        self._sync_one_way('Skill_Library', 'RJK_SKILL')
    
    def sync_rjk_to_skill_library(self):
        """RJK_SKILL → Skill_Library 同步"""
        self._sync_one_way('RJK_SKILL', 'Skill_Library')
    
    def sync_rjk_to_unified(self):
        """RJK_SKILL → 3_统一技能库 同步"""
        self._sync_one_way('RJK_SKILL', '3_统一技能库')
    
    def sync_rjk_to_archive(self):
        """RJK_SKILL → RJK_SKILL_ARCHIVED 同步"""
        self._sync_one_way('RJK_SKILL', 'RJK_SKILL_ARCHIVED')
    
    def sync_unified_to_archive(self):
        """3_统一技能库 → RJK_SKILL_ARCHIVED 同步"""
        self._sync_one_way('3_统一技能库', 'RJK_SKILL_ARCHIVED')
    
    def _sync_one_way(self, source_lib: str, target_lib: str):
        """单向同步"""
        source_client = self.clients.get(source_lib)
        target_client = self.clients.get(target_lib)
        
        if not source_client or not target_client:
            print(f"客户端未配置: {source_lib} 或 {target_lib}")
            return
        
        # 获取源库数据
        result = source_client.fetch_skills(source_lib)
        if result['code'] != 0:
            print(f"获取 {source_lib} 数据失败: {result['message']}")
            return
        
        # 同步每个技能
        for skill in result.get('data', []):
            # 转换格式
            converted = self.converter.convert(skill, source_lib, target_lib)
            
            # 获取目标库现有数据
            target_result = target_client.fetch_skills(target_lib)
            existing_skills = {s['skill_id']: s for s in target_result.get('data', [])}
            
            if converted['skill_id'] in existing_skills:
                # 冲突检测与解决
                existing = existing_skills[converted['skill_id']]
                resolved = self.resolver.resolve(converted, existing)
                
                if resolved == converted:
                    target_client.update_skill(converted['skill_id'], converted, target_lib)
            else:
                # 新增技能
                target_client.push_skill(converted, target_lib)
    
    def start(self):
        """启动同步工作流"""
        print("启动技能库同步工作流...")
        self.scheduler.start()
    
    def stop(self):
        """停止同步工作流"""
        print("停止技能库同步工作流...")
        self.scheduler.stop()
```

---

## 四、配置文件

### 4.1 同步配置 (config/sync.yaml)

```yaml
# 同步配置
sync:
  # 冲突解决策略: latest | source | target | manual
  conflict_strategy: latest
  
  # 超时配置（秒）
  timeout:
    connection: 30
    read: 60
    write: 60
  
  # 重试配置
  retry:
    max_attempts: 3
    delay: 5  # 重试间隔（秒）
  
  # 技能库配置
  libraries:
    Skill_Library:
      url: http://localhost:8001/api
      api_key: ${SKILL_LIBRARY_API_KEY}
      enabled: true
    
    RJK_SKILL:
      url: http://localhost:8002/api
      api_key: ${RJK_SKILL_API_KEY}
      enabled: true
    
    3_统一技能库:
      url: http://localhost:8003/api
      api_key: ${UNIFIED_SKILL_API_KEY}
      enabled: true
    
    RJK_SKILL_ARCHIVED:
      url: http://localhost:8004/api
      api_key: ${ARCHIVE_API_KEY}
      enabled: true

# 监控配置
monitoring:
  enabled: true
  metrics_port: 9090
  alert_threshold:
    sync_failure_rate: 0.1  # 同步失败率阈值
    latency_threshold: 10   # 延迟阈值（秒）
```

### 4.2 启动脚本

```bash
#!/bin/bash
# start_sync.sh

# 设置环境变量
export SKILL_LIBRARY_API_KEY="your-api-key-here"
export RJK_SKILL_API_KEY="your-api-key-here"
export UNIFIED_SKILL_API_KEY="your-api-key-here"
export ARCHIVE_API_KEY="your-api-key-here"

# 启动同步服务
python -m sync_workflow --config config/sync.yaml
```

---

## 五、同步状态监控

### 5.1 监控指标

| 指标 | 说明 | 单位 | 告警阈值 |
|-----|------|-----|---------|
| sync_total_count | 同步任务总数 | 次 | - |
| sync_success_count | 同步成功次数 | 次 | - |
| sync_failure_count | 同步失败次数 | 次 | > 5次/小时 |
| sync_latency_avg | 平均同步延迟 | 毫秒 | > 5000 |
| conflict_count | 冲突解决次数 | 次 | > 10次/天 |
| data_transfer_size | 数据传输量 | MB | - |

### 5.2 状态查询API

#### GET /api/v1/sync/status - 获取同步状态

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "last_sync_time": "2026-05-11T14:30:00Z",
    "sync_status": "running",
    "sync_tasks": [
      {
        "task_id": "sync_skill_lib_to_rjk",
        "status": "success",
        "last_run": "2026-05-11T14:25:00Z",
        "next_run": "2026-05-11T14:30:00Z",
        "success_count": 150,
        "failure_count": 2
      },
      {
        "task_id": "sync_rjk_to_unified",
        "status": "running",
        "last_run": "2026-05-11T14:20:00Z",
        "next_run": "2026-05-11T14:30:00Z",
        "success_count": 120,
        "failure_count": 0
      }
    ],
    "conflicts": {
      "total": 5,
      "resolved": 4,
      "pending": 1
    }
  }
}
```

#### GET /api/v1/sync/history - 获取同步历史

**查询参数**:
| 参数 | 类型 | 说明 |
|-----|------|-----|
| start_time | string | 开始时间 |
| end_time | string | 结束时间 |
| task_id | string | 任务ID（可选） |

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "timestamp": "2026-05-11T14:30:00Z",
      "task_id": "sync_skill_lib_to_rjk",
      "status": "success",
      "records_processed": 25,
      "records_created": 5,
      "records_updated": 18,
      "records_deleted": 0,
      "latency_ms": 1200
    }
  ]
}
```

---

## 六、故障处理

### 6.1 故障类型与处理

| 故障类型 | 检测方式 | 处理策略 | 恢复动作 |
|---------|---------|---------|---------|
| 网络连接失败 | 连接超时 | 重试3次，间隔5秒 | 自动恢复 |
| API认证失败 | 401/403响应 | 记录日志，通知管理员 | 人工介入 |
| 数据格式错误 | Schema校验失败 | 跳过该记录，记录错误 | 数据修复后重新同步 |
| 冲突无法解决 | 手动策略触发 | 记录冲突事件 | 人工审核 |
| 目标库不可用 | 连续失败>5次 | 暂停同步，通知管理员 | 服务恢复后自动重启 |

### 6.2 告警通知

```json
{
  "alert_id": "sync_failure_20260511_001",
  "timestamp": "2026-05-11T14:35:00Z",
  "level": "critical",
  "message": "RJK_SKILL → 3_统一技能库 同步连续失败5次",
  "details": {
    "task_id": "sync_rjk_to_unified",
    "last_error": "Connection timeout",
    "retry_count": 5,
    "next_retry": "2026-05-11T14:40:00Z"
  },
  "recipients": ["devops@example.com", "skill-manager@example.com"],
  "notification_methods": ["email", "dingtalk"]
}
```

---

## 七、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含4个技能库的完整同步机制设计 | devops + skill-manager |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: devops + skill-manager  
**状态**: ✅ 完成

