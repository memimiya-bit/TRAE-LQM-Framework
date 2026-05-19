
# ETL技能注册和版本管理系统方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: developer + devops
&gt; **状态**: 📝 编写中

---

## 一、系统概述

### 1.1 系统定位

技能注册和版本管理系统是ETL技能库的核心基础设施，负责：
- **技能注册**：将新技能录入技能库
- **版本管理**：管理技能的版本演进
- **生命周期管理**：技能从创建到归档的全生命周期
- **检索查询**：支持技能的快速检索和定位

### 1.2 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    技能注册和版本管理系统                         │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐        │
│  │   REST API   │   │   GraphQL    │   │   CLI工具    │        │
│  │   接口层     │   │   查询层     │   │   命令行工具 │        │
│  └──────┬───────┘   └──────┬───────┘   └──────┬───────┘        │
│         │                  │                  │                  │
│         ▼                  ▼                  ▼                  │
│  ┌──────────────────────────────────────────────────────┐        │
│  │              业务逻辑层（Service层）                   │        │
│  │  ├─ SkillRegistryService    - 技能注册服务           │        │
│  │  ├─ VersionManagerService   - 版本管理服务           │        │
│  │  ├─ LifecycleService        - 生命周期服务           │        │
│  │  └─ SearchService           - 检索服务               │        │
│  └──────┬───────────────────────────────────┬──────────┘        │
│         │                                   │                    │
│         ▼                                   ▼                    │
│  ┌─────────────────┐              ┌─────────────────┐           │
│  │   元数据存储    │              │   技能包存储     │           │
│  │  (PostgreSQL)   │              │   (文件系统)     │           │
│  └─────────────────┘              └─────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 二、目录结构

```
etl-skill-registry/
├── api/                    # API接口层
│   ├── v1/                # API v1版本
│   │   ├── skills.py      # 技能相关接口
│   │   ├── versions.py    # 版本管理接口
│   │   └── search.py      # 检索接口
│   └── __init__.py
├── service/               # 业务逻辑层
│   ├── registry_service.py    # 技能注册服务
│   ├── version_service.py     # 版本管理服务
│   ├── lifecycle_service.py   # 生命周期服务
│   └── search_service.py      # 检索服务
├── repository/            # 数据访问层
│   ├── skill_repo.py      # 技能元数据存储
│   └── package_repo.py    # 技能包存储
├── model/                 # 数据模型
│   ├── skill.py           # 技能元数据模型
│   ├── version.py         # 版本信息模型
│   └── lifecycle.py       # 生命周期状态模型
├── schema/                # JSON Schema定义
│   └── skill_schema.json  # 技能元数据Schema
├── utils/                 # 工具函数
│   ├── validator.py       # Schema校验工具
│   ├── versioner.py       # 版本号处理工具
│   └── search_helper.py   # 检索辅助工具
├── cli/                   # 命令行工具
│   └── skill_cli.py       # CLI入口
├── config/                # 配置文件
│   ├── database.yaml      # 数据库配置
│   └── storage.yaml       # 存储配置
├── tests/                 # 测试用例
│   ├── test_registry.py   # 注册测试
│   ├── test_version.py    # 版本测试
│   └── test_search.py     # 检索测试
└── main.py                # 应用入口
```

---

## 三、API接口文档

### 3.1 技能注册接口

#### POST /api/v1/skills - 注册新技能

**请求体**:
```json
{
  "skill_id": "ETL-EX-02-01",
  "skill_name": "数据库连接",
  "version": "v1.0.0",
  "category": "数据提取",
  "tier": "L1",
  "pipeline_phase": "T1-T10",
  "description": "建立与各类数据库的连接",
  "owner": "developer",
  "tags": ["数据库", "JDBC"],
  "inputs": [...],
  "outputs": [...]
}
```

**成功响应** (201 Created):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "version": "v1.0.0",
    "status": "draft",
    "created_at": "2026-05-11T09:00:00Z",
    "registration_id": "reg-20260511-001"
  }
}
```

**失败响应** (400 Bad Request):
```json
{
  "code": 400,
  "message": "技能ID格式不正确",
  "errors": ["skill_id格式必须符合ETL-{域}-{类别}-{序号}"]
}
```

#### GET /api/v1/skills/{skill_id} - 获取技能详情

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "skill_name": "数据库连接",
    "version": "v1.0.0",
    "category": "数据提取",
    "tier": "L1",
    "pipeline_phase": "T1-T10",
    "description": "建立与各类数据库的连接",
    "owner": "developer",
    "status": "active",
    "tags": ["数据库", "JDBC"],
    "metrics": {...},
    "created_at": "2026-05-10T08:00:00Z",
    "updated_at": "2026-05-11T10:00:00Z"
  }
}
```

#### PUT /api/v1/skills/{skill_id} - 更新技能信息

**请求体**:
```json
{
  "skill_name": "数据库连接（更新）",
  "description": "更新后的描述",
  "tags": ["数据库", "JDBC", "更新"]
}
```

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "updated_at": "2026-05-11T11:00:00Z"
  }
}
```

#### DELETE /api/v1/skills/{skill_id} - 删除技能

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "status": "archived"
  }
}
```

### 3.2 版本管理接口

#### POST /api/v1/skills/{skill_id}/versions - 创建新版本

**请求体**:
```json
{
  "version": "v1.1.0",
  "change_type": "minor",
  "changelog": "新增MySQL 8.0支持",
  "parent_version": "v1.0.0"
}
```

**成功响应** (201 Created):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "version": "v1.1.0",
    "change_type": "minor",
    "changelog": "新增MySQL 8.0支持",
    "created_at": "2026-05-11T12:00:00Z"
  }
}
```

#### GET /api/v1/skills/{skill_id}/versions - 获取版本列表

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "version": "v1.1.0",
      "change_type": "minor",
      "changelog": "新增MySQL 8.0支持",
      "status": "active",
      "created_at": "2026-05-11T12:00:00Z"
    },
    {
      "version": "v1.0.0",
      "change_type": "major",
      "changelog": "初始版本",
      "status": "deprecated",
      "created_at": "2026-05-10T08:00:00Z"
    }
  ]
}
```

#### GET /api/v1/skills/{skill_id}/versions/{version} - 获取特定版本

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "version": "v1.1.0",
    "change_type": "minor",
    "changelog": "新增MySQL 8.0支持",
    "metadata": {...},
    "download_url": "/download/ETL-EX-02-01/v1.1.0",
    "created_at": "2026-05-11T12:00:00Z"
  }
}
```

#### PUT /api/v1/skills/{skill_id}/versions/{version}/status - 更新版本状态

**请求体**:
```json
{
  "status": "deprecated"
}
```

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "version": "v1.0.0",
    "status": "deprecated"
  }
}
```

### 3.3 检索接口

#### GET /api/v1/skills/search - 检索技能

**查询参数**:
| 参数 | 类型 | 说明 | 示例 |
|-----|------|-----|-----|
| q | string | 搜索关键词 | 数据库 |
| category | string | 技能类别 | 数据提取 |
| tier | string | 技能层级 | L1 |
| owner | string | 负责人 | developer |
| status | string | 技能状态 | active |
| page | integer | 页码 | 1 |
| size | integer | 每页数量 | 20 |

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 15,
    "page": 1,
    "size": 20,
    "skills": [
      {
        "skill_id": "ETL-EX-02-01",
        "skill_name": "数据库连接",
        "category": "数据提取",
        "tier": "L1",
        "version": "v1.1.0",
        "status": "active"
      },
      ...
    ]
  }
}
```

#### GET /api/v1/categories - 获取技能类别列表

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {"category": "数据提取", "count": 25},
    {"category": "数据转换", "count": 30},
    {"category": "数据加载", "count": 15},
    {"category": "数据质量", "count": 20},
    {"category": "数据监控", "count": 10}
  ]
}
```

### 3.4 生命周期管理接口

#### POST /api/v1/skills/{skill_id}/lifecycle - 变更技能状态

**请求体**:
```json
{
  "action": "activate",
  "reason": "审核通过，正式上线"
}
```

**支持的action**:
| action | 说明 | 前置状态 |
|--------|-----|---------|
| activate | 激活技能 | draft |
| deprecate | 标记废弃 | active |
| archive | 归档技能 | deprecated |
| restore | 从归档恢复 | archived |

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-02-01",
    "status": "active",
    "action": "activate",
    "changed_at": "2026-05-11T13:00:00Z",
    "reason": "审核通过，正式上线"
  }
}
```

---

## 四、数据库设计

### 4.1 技能表 (skills)

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|-----|-----|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 主键 |
| skill_id | VARCHAR(50) | UNIQUE NOT NULL | 技能唯一标识 |
| skill_name | VARCHAR(100) | NOT NULL | 技能名称 |
| category | VARCHAR(50) | NOT NULL | 技能类别 |
| tier | VARCHAR(10) | NOT NULL | 技能层级 |
| pipeline_phase | VARCHAR(20) | | 流水线阶段 |
| description | TEXT | | 技能描述 |
| owner | VARCHAR(50) | NOT NULL | 负责人 |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'draft' | 技能状态 |
| metadata_json | TEXT | | 元数据JSON |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |
| last_used_at | DATETIME | | 最后使用时间 |

### 4.2 版本表 (versions)

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|-----|-----|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 主键 |
| skill_id | VARCHAR(50) | FOREIGN KEY | 关联技能ID |
| version | VARCHAR(20) | NOT NULL | 版本号 |
| change_type | VARCHAR(20) | NOT NULL | 变更类型 |
| changelog | TEXT | | 变更日志 |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'active' | 版本状态 |
| package_path | VARCHAR(255) | | 技能包路径 |
| created_at | DATETIME | NOT NULL | 创建时间 |

### 4.3 标签表 (tags)

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|-----|-----|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 主键 |
| skill_id | VARCHAR(50) | FOREIGN KEY | 关联技能ID |
| tag | VARCHAR(50) | NOT NULL | 标签名称 |

### 4.4 依赖表 (dependencies)

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|-----|-----|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | 主键 |
| skill_id | VARCHAR(50) | FOREIGN KEY | 技能ID |
| depends_on_skill_id | VARCHAR(50) | NOT NULL | 依赖的技能ID |

### 4.5 索引设计

| 表名 | 索引名称 | 字段 | 类型 |
|-----|---------|-----|-----|
| skills | idx_skill_id | skill_id | UNIQUE |
| skills | idx_category | category | NORMAL |
| skills | idx_tier | tier | NORMAL |
| skills | idx_status | status | NORMAL |
| skills | idx_owner | owner | NORMAL |
| versions | idx_skill_version | skill_id, version | UNIQUE |
| tags | idx_skill_tag | skill_id, tag | UNIQUE |

---

## 五、版本管理脚本

### 5.1 版本号生成脚本

```python
# versioner.py

import re
from typing import Tuple

VERSION_PATTERN = r"^v(\d+)\.(\d+)\.(\d+)$"

def parse_version(version_str: str) -> Tuple[int, int, int]:
    """解析版本号"""
    match = re.match(VERSION_PATTERN, version_str)
    if not match:
        raise ValueError(f"无效的版本号格式: {version_str}")
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))

def bump_version(version_str: str, change_type: str) -> str:
    """生成新版本号"""
    major, minor, patch = parse_version(version_str)
    
    if change_type == "major":
        major += 1
        minor = 0
        patch = 0
    elif change_type == "minor":
        minor += 1
        patch = 0
    elif change_type == "patch":
        patch += 1
    else:
        raise ValueError(f"未知的变更类型: {change_type}")
    
    return f"v{major}.{minor}.{patch}"

def compare_versions(v1: str, v2: str) -> int:
    """比较两个版本号"""
    major1, minor1, patch1 = parse_version(v1)
    major2, minor2, patch2 = parse_version(v2)
    
    if major1 > major2:
        return 1
    elif major1 < major2:
        return -1
    
    if minor1 > minor2:
        return 1
    elif minor1 < minor2:
        return -1
    
    if patch1 > patch2:
        return 1
    elif patch1 < patch2:
        return -1
    
    return 0
```

### 5.2 技能包管理脚本

```python
# package_manager.py

import os
import json
import shutil
from datetime import datetime
from typing import Dict, Any

class PackageManager:
    """技能包管理器"""
    
    def __init__(self, base_path: str = "storage/skills"):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)
    
    def get_package_path(self, skill_id: str, version: str) -> str:
        """获取技能包路径"""
        return os.path.join(self.base_path, skill_id, version)
    
    def save_package(self, skill_id: str, version: str, metadata: Dict[str, Any]) -> str:
        """保存技能包"""
        package_path = self.get_package_path(skill_id, version)
        os.makedirs(package_path, exist_ok=True)
        
        # 保存元数据
        metadata_path = os.path.join(package_path, "metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        # 保存版本信息
        version_info = {
            "skill_id": skill_id,
            "version": version,
            "saved_at": datetime.now().isoformat(),
            "package_path": package_path
        }
        version_path = os.path.join(package_path, "version.json")
        with open(version_path, 'w', encoding='utf-8') as f:
            json.dump(version_info, f, ensure_ascii=False, indent=2)
        
        return package_path
    
    def load_package(self, skill_id: str, version: str) -> Dict[str, Any]:
        """加载技能包"""
        package_path = self.get_package_path(skill_id, version)
        metadata_path = os.path.join(package_path, "metadata.json")
        
        if not os.path.exists(metadata_path):
            raise FileNotFoundError(f"技能包不存在: {skill_id}/{version}")
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def list_versions(self, skill_id: str) -> list:
        """列出技能的所有版本"""
        skill_path = os.path.join(self.base_path, skill_id)
        if not os.path.exists(skill_path):
            return []
        
        versions = []
        for item in os.listdir(skill_path):
            item_path = os.path.join(skill_path, item)
            if os.path.isdir(item_path):
                versions.append(item)
        
        return sorted(versions, key=lambda v: tuple(map(int, v[1:].split('.'))), reverse=True)
    
    def delete_version(self, skill_id: str, version: str) -> bool:
        """删除指定版本"""
        package_path = self.get_package_path(skill_id, version)
        if os.path.exists(package_path):
            shutil.rmtree(package_path)
            return True
        return False
```

### 5.3 CLI命令行工具

```python
# skill_cli.py

import argparse
import json
from typing import Optional

class SkillCLI:
    """技能管理命令行工具"""
    
    def __init__(self):
        self.parser = argparse.ArgumentParser(description="ETL技能管理工具")
        self.subparsers = self.parser.add_subparsers(dest='command')
        
        # register 命令
        reg_parser = self.subparsers.add_parser('register', help='注册技能')
        reg_parser.add_argument('-f', '--file', required=True, help='技能元数据JSON文件')
        
        # version 命令
        ver_parser = self.subparsers.add_parser('version', help='版本管理')
        ver_parser.add_argument('skill_id', help='技能ID')
        ver_parser.add_argument('-b', '--bump', choices=['major', 'minor', 'patch'], 
                               help='升级版本类型')
        ver_parser.add_argument('-c', '--changelog', help='变更日志')
        
        # search 命令
        search_parser = self.subparsers.add_parser('search', help='搜索技能')
        search_parser.add_argument('-q', '--query', help='搜索关键词')
        search_parser.add_argument('-c', '--category', help='技能类别')
        search_parser.add_argument('-t', '--tier', help='技能层级')
        
        # status 命令
        status_parser = self.subparsers.add_parser('status', help='变更技能状态')
        status_parser.add_argument('skill_id', help='技能ID')
        status_parser.add_argument('action', choices=['activate', 'deprecate', 'archive', 'restore'])
        status_parser.add_argument('-r', '--reason', help='变更原因')
    
    def run(self):
        args = self.parser.parse_args()
        
        if args.command == 'register':
            self._handle_register(args.file)
        elif args.command == 'version':
            self._handle_version(args)
        elif args.command == 'search':
            self._handle_search(args)
        elif args.command == 'status':
            self._handle_status(args)
        else:
            self.parser.print_help()
    
    def _handle_register(self, file_path: str):
        """处理注册命令"""
        with open(file_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # 调用注册服务
        from service.registry_service import SkillRegistryService
        service = SkillRegistryService()
        result = service.register_skill(metadata)
        
        print(f"技能注册成功: {result['skill_id']} v{result['version']}")
    
    def _handle_version(self, args):
        """处理版本命令"""
        from service.version_service import VersionManagerService
        service = VersionManagerService()
        
        if args.bump:
            result = service.create_version(
                skill_id=args.skill_id,
                change_type=args.bump,
                changelog=args.changelog
            )
            print(f"新版本创建成功: {result['version']}")
        else:
            versions = service.list_versions(args.skill_id)
            print("\n".join(versions))
    
    def _handle_search(self, args):
        """处理搜索命令"""
        from service.search_service import SearchService
        service = SearchService()
        
        results = service.search(
            query=args.query,
            category=args.category,
            tier=args.tier
        )
        
        for skill in results['skills']:
            print(f"{skill['skill_id']} - {skill['skill_name']}")
    
    def _handle_status(self, args):
        """处理状态变更命令"""
        from service.lifecycle_service import LifecycleService
        service = LifecycleService()
        
        result = service.change_status(
            skill_id=args.skill_id,
            action=args.action,
            reason=args.reason
        )
        
        print(f"状态变更成功: {args.skill_id} -> {result['status']}")

if __name__ == '__main__':
    cli = SkillCLI()
    cli.run()
```

---

## 六、配置文件

### 6.1 数据库配置 (config/database.yaml)

```yaml
# 数据库连接配置
database:
  host: localhost
  port: 5432
  database: etl_skill_registry
  username: etl_user
  password: ${DB_PASSWORD}
  connection_pool_size: 20
  max_overflow: 10

# 连接池配置
pool:
  timeout: 30
  recycle: 3600
```

### 6.2 存储配置 (config/storage.yaml)

```yaml
# 技能包存储配置
storage:
  base_path: /data/etl_skills
  backup_path: /data/etl_skills_backup
  
  # 存储层级配置
  hot_layer:
    path: /data/etl_skills/hot
    max_size: 10GB
    retention_days: 30
  
  warm_layer:
    path: /data/etl_skills/warm
    max_size: 50GB
    retention_days: 90
  
  cold_layer:
    path: /data/etl_skills/cold
    max_size: 200GB
    retention_days: 365

# 版本保留策略
version_policy:
  keep_latest: 5
  keep_major: 3
  keep_minor: 2
```

---

## 七、安全与权限

### 7.1 API认证

| 认证方式 | 适用场景 | 说明 |
|---------|---------|-----|
| API Key | 服务端调用 | 在请求头中携带 X-API-Key |
| JWT Token | 用户访问 | 通过OAuth2获取Token |
| Basic Auth | 管理后台 | 用户名密码认证 |

### 7.2 权限控制

| 操作 | 所需权限 | 说明 |
|-----|---------|-----|
| 查看技能 | Level 1 | 只读权限 |
| 注册技能 | Level 2 | 读写权限 |
| 更新技能 | Level 2 | 读写权限 |
| 删除技能 | Level 4 | 管理权限 |
| 管理版本 | Level 3 | 执行权限 |
| 变更状态 | Level 3 | 执行权限 |

### 7.3 审计日志

```json
{
  "timestamp": "2026-05-11T14:00:00Z",
  "actor": "developer",
  "action": "register",
  "target": "ETL-EX-02-01",
  "details": {
    "version": "v1.0.0",
    "category": "数据提取"
  },
  "result": "success",
  "ip_address": "192.168.1.100"
}
```

---

## 八、部署与运维

### 8.1 Docker部署

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 8.2 Kubernetes部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: etl-skill-registry
spec:
  replicas: 3
  selector:
    matchLabels:
      app: etl-skill-registry
  template:
    metadata:
      labels:
        app: etl-skill-registry
    spec:
      containers:
      - name: etl-skill-registry
        image: etl-skill-registry:latest
        ports:
        - containerPort: 8000
        env:
        - name: DB_HOST
          value: postgres-service
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: password
```

---

## 九、监控与告警

### 9.1 监控指标

| 指标 | 说明 | 阈值 |
|-----|------|-----|
| api_requests_total | API请求总数 | - |
| api_requests_success | API成功请求数 | - |
| api_requests_failure | API失败请求数 | > 5% |
| skill_registrations_total | 技能注册总数 | - |
| version_creations_total | 版本创建总数 | - |
| search_latency_seconds | 检索延迟 | > 1s |
| database_connections | 数据库连接数 | > 80% |

### 9.2 告警规则

| 告警类型 | 触发条件 | 通知方式 |
|---------|---------|---------|
| API失败率过高 | 失败率 > 5%持续5分钟 | 邮件 + 钉钉 |
| 数据库连接池耗尽 | 连接数 > 90% | 邮件 + 电话 |
| 服务不可用 | 健康检查失败 | 电话 + 短信 |
| 存储容量不足 | 存储使用 > 85% | 邮件 |

---

## 十、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含完整的技能注册和版本管理系统设计 | developer + devops |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: developer + devops  
**状态**: ✅ 完成

