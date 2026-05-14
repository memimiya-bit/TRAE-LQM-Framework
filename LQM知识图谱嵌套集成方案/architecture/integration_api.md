# LQM知识图谱嵌套集成方案 - API集成设计

## 1. API架构概述

本方案设计了完整的RESTful API体系，支持知识图谱操作和进化引擎交互。

```mermaid
graph TB
    subgraph API层
        KG[知识图谱API]
        EV[进化引擎API]
        DI[诊断服务API]
    end
    
    subgraph 核心层
        KGC[KnowledgeGraphCore]
        EVC[EvolutionEngine]
        DIC[Diagnoser]
    end
    
    KG --> KGC
    EV --> EVC
    DI --> DIC
    KGC --> EVC
    DIC --> KGC
```

## 2. 知识图谱API

### 2.1 节点管理

| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 创建节点 | POST | `/api/v1/kg/nodes` | 添加知识实体 |
| 获取节点 | GET | `/api/v1/kg/nodes/{id}` | 获取节点详情 |
| 列表节点 | GET | `/api/v1/kg/nodes` | 查询节点列表 |
| 更新节点 | PUT | `/api/v1/kg/nodes/{id}` | 更新节点属性 |
| 删除节点 | DELETE | `/api/v1/kg/nodes/{id}` | 删除节点 |

#### 2.1.1 创建节点

**请求体：**
```json
{
    "entity_type": "service",
    "name": "user_service",
    "properties": {
        "status": "running",
        "version": "v1.0.0"
    },
    "confidence": 0.95
}
```

**响应：**
```json
{
    "status": "success",
    "node_id": "uuid-12345",
    "entity_type": "service",
    "name": "user_service",
    "created_at": "2024-01-01T10:00:00Z"
}
```

### 2.2 关系管理

| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 创建关系 | POST | `/api/v1/kg/edges` | 添加关系边 |
| 获取关系 | GET | `/api/v1/kg/edges/{id}` | 获取关系详情 |
| 删除关系 | DELETE | `/api/v1/kg/edges/{id}` | 删除关系 |

#### 2.2.1 创建关系

**请求体：**
```json
{
    "source_id": "uuid-12345",
    "target_id": "uuid-67890",
    "relation_type": "calls",
    "confidence": 0.9,
    "strength": 0.85
}
```

### 2.3 图谱查询

| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 模式查询 | POST | `/api/v1/kg/query` | 三元组模式匹配 |
| 关系推理 | POST | `/api/v1/kg/reason` | 关系推理查询 |
| 导出图谱 | GET | `/api/v1/kg/export` | 导出图谱数据 |
| 统计信息 | GET | `/api/v1/kg/stats` | 获取图谱统计 |

#### 2.3.1 模式查询

**请求体：**
```json
{
    "subject": "uuid-12345",
    "predicate": "calls",
    "object": null
}
```

**响应：**
```json
{
    "results": [
        {
            "subject": "uuid-12345",
            "predicate": "calls",
            "object": "uuid-67890"
        }
    ]
}
```

## 3. 进化引擎API

### 3.1 经验管理

| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 提交经验 | POST | `/api/v1/evolve/experience` | 提交学习经验 |
| 获取状态 | GET | `/api/v1/evolve/status` | 获取进化状态 |
| 获取模式 | GET | `/api/v1/evolve/patterns` | 获取发现的模式 |
| 获取统计 | GET | `/api/v1/evolve/stats` | 获取进化统计 |
| 重置引擎 | POST | `/api/v1/evolve/reset` | 重置进化引擎 |

#### 3.1.1 提交经验

**请求体：**
```json
{
    "skill": "etl_pipeline",
    "context": {
        "data_size": "large",
        "format": "json",
        "related_service": "orders"
    },
    "outcome": {
        "success": true,
        "performance_score": 0.95
    }
}
```

**响应：**
```json
{
    "status": "evolved",
    "new_patterns": [
        {
            "pattern_id": "pattern-abc",
            "skill": "etl_pipeline",
            "confidence": 0.92,
            "frequency": 3
        }
    ],
    "total_experiences": 15
}
```

## 4. 诊断服务API

### 4.1 诊断接口

| 接口 | 方法 | 路径 | 描述 |
|------|------|------|------|
| 提交症状 | POST | `/api/v1/diagnosis/symptom` | 提交问题症状 |
| 获取原因 | GET | `/api/v1/diagnosis/causes` | 查找根本原因 |
| 获取方案 | GET | `/api/v1/diagnosis/solutions` | 获取解决方案 |
| 优化建议 | GET | `/api/v1/diagnosis/optimizations` | 获取优化建议 |

#### 4.1.1 提交症状

**请求体：**
```json
{
    "symptom": "high_latency",
    "context": {
        "service": "orders",
        "latency_ms": 350,
        "error_rate": 0.02
    }
}
```

**响应：**
```json
{
    "problem": "high_latency",
    "root_cause_path": ["high_latency", "database_timeout"],
    "root_cause": "database_timeout",
    "solutions": ["optimize_queries", "increase_connection_pool"],
    "confidence": 0.85
}
```

## 5. API安全

### 5.1 认证机制

```python
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前用户"""
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return user
```

### 5.2 权限控制

| 角色 | 权限 | 可访问接口 |
|------|------|-----------|
| admin | 全部 | 所有API |
| editor | 读写 | 节点、关系、经验 |
| viewer | 只读 | 查询、统计 |

## 6. 错误处理

### 6.1 错误响应格式

```json
{
    "error": {
        "code": 404,
        "message": "Node not found",
        "detail": "Entity with ID 'uuid-123' does not exist",
        "timestamp": "2024-01-01T10:00:00Z"
    }
}
```

### 6.2 错误码定义

| 错误码 | 含义 | 描述 |
|--------|------|------|
| 400 | 客户端错误 | 请求参数无效 |
| 401 | 未认证 | 需要登录 |
| 403 | 未授权 | 权限不足 |
| 404 | 未找到 | 资源不存在 |
| 500 | 服务器错误 | 内部错误 |

## 7. API版本控制

```
/api/v1/kg/nodes    # 版本1
/api/v2/kg/nodes    # 版本2
```

### 版本策略

| 版本 | 状态 | 说明 |
|------|------|------|
| v1 | 稳定 | 当前生产版本 |
| v2 | 开发 | 新功能开发中 |

## 8. 限流与熔断

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/evolve/experience")
@limiter.limit("100/minute")
async def submit_experience(experience: Experience):
    """提交经验 - 限流: 100次/分钟"""
    pass
```

## 9. API文档

### Swagger UI

访问地址：`http://localhost:8000/docs`

### Redoc

访问地址：`http://localhost:8000/redoc`
