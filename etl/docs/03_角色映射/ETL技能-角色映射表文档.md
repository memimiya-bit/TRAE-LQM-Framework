
# ETL技能-角色映射表文档

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: skill-manager + system-manager
&gt; **状态**: ✅ 完成

---

## 一、概述

### 1.1 映射表定位

技能-角色映射表定义了19个Agent角色与ETL技能体系之间的授权关系，实现：
- **权限控制**：确保每个角色只能访问其职责范围内的技能
- **职责分工**：明确各角色在ETL流程中的具体任务
- **协作流程**：支持多角色协同完成复杂ETL任务

### 1.2 角色权限层级

| 权限级别 | 角色名称 | 数量 | 说明 |
|---------|---------|------|-----|
| **Level 4** | system-manager | 1 | 系统最高权限，可管理所有资源 |
| **Level 3** | tech-expert, data-scientist, skill-manager, langchain-orchestrator, devops, project-manager | 6 | 执行权限，可执行技术任务 |
| **Level 2** | learning-hacker, humanities-scholar, trend-forecast, expert-biz-doctor, memory-butler, master-mentor, math-professor, product-manager, developer, business, qa, analyst | 12 | 读写权限，可读写相关资源 |

---

## 二、技能域与角色映射

### 2.1 技能域概览

| 技能域 | 编码 | 职责描述 | 关联角色 |
|-------|------|---------|---------|
| 数据提取 | EX | 从源系统获取数据 | data-scientist, developer |
| 数据转换 | TR | 数据清洗、格式转换 | data-scientist, tech-expert |
| 数据加载 | LD | 将数据写入目标系统 | developer, devops |
| 数据质量 | QU | 数据校验、质量评估 | qa, analyst |
| 数据监控 | MO | 监控ETL流程状态 | devops, master-mentor |

### 2.2 完整映射表

#### 2.2.1 Level 4 角色

| 角色 | 技能域权限 | 具体技能权限 | 说明 |
|-----|-----------|-------------|-----|
| **system-manager** | EX, TR, LD, QU, MO | 全部技能 | 系统最高权限，可执行所有ETL操作 |

#### 2.2.2 Level 3 角色

| 角色 | 数据提取(EX) | 数据转换(TR) | 数据加载(LD) | 数据质量(QU) | 数据监控(MO) | 说明 |
|-----|-------------|-------------|-------------|-------------|-------------|-----|
| **tech-expert** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐⭐ | 架构设计、性能优化 |
| **data-scientist** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐ | 数据处理、特征工程 |
| **skill-manager** | ⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐⭐ | 技能库管理、版本控制 |
| **langchain-orchestrator** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐ | 流程编排、知识检索 |
| **devops** | ⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | 部署运维、监控告警 |
| **project-manager** | ⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 项目规划、进度跟踪 |

#### 2.2.3 Level 2 角色

| 角色 | 数据提取(EX) | 数据转换(TR) | 数据加载(LD) | 数据质量(QU) | 数据监控(MO) | 说明 |
|-----|-------------|-------------|-------------|-------------|-------------|-----|
| **developer** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐ | ⭐ | 脚本开发、API集成 |
| **learning-hacker** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐ | 技能学习、知识沉淀 |
| **humanities-scholar** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐ | ⭐ | 文档整理、知识建模 |
| **trend-forecast** | ⭐ | ⭐⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐ | 趋势分析、预测模型 |
| **expert-biz-doctor** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐ | 业务分析、ROI评估 |
| **memory-butler** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐⭐ | 记忆存储、知识库管理 |
| **master-mentor** | ⭐ | ⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 质量保证、最佳实践 |
| **math-professor** | ⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ | ⭐ | 算法验证、数学模型 |
| **product-manager** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐ | 需求分析、产品设计 |
| **business** | ⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐ | ⭐ | 业务流程、规则定义 |
| **qa** | ⭐ | ⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 测试验证、质量保障 |
| **analyst** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ | 数据分析、报表生成 |

**权限等级说明**:
- ⭐⭐⭐：完全权限（创建、读取、更新、删除）
- ⭐⭐：部分权限（创建、读取、更新）
- ⭐：只读权限（仅读取）

---

## 三、T1-T45流水线角色分工

### 3.1 阶段划分

| 阶段 | 范围 | 名称 | 核心角色 |
|-----|-----|------|---------|
| **阶段0** | T1-T10 | 系统初始化 | project-manager, tech-expert |
| **阶段1** | T11-T20 | 核心开发 | developer, data-scientist |
| **阶段2** | T21-T30 | 系统优化 | tech-expert, master-mentor |
| **阶段3** | T31-T40 | 部署发布 | devops, qa |
| **阶段4** | T41-T45 | 维护迭代 | devops, skill-manager |

### 3.2 详细任务分工

#### 阶段0：系统初始化 (T1-T10)

| 任务 | 负责人 | 协同角色 | 说明 |
|-----|-------|---------|-----|
| T1: 需求分析 | project-manager | expert-biz-doctor | 收集业务需求 |
| T2: 架构设计 | tech-expert | data-scientist | 设计ETL架构 |
| T3: 技能库规划 | skill-manager | system-manager | 规划技能结构 |
| T4: 资源评估 | devops | project-manager | 评估硬件资源 |
| T5: 环境搭建 | devops | tech-expert | 部署基础设施 |
| T6: 数据库设计 | tech-expert | data-scientist | 设计数据模型 |
| T7: 权限配置 | system-manager | skill-manager | 配置角色权限 |
| T8: 监控部署 | devops | master-mentor | 部署监控系统 |
| T9: 测试环境 | qa | devops | 搭建测试环境 |
| T10: 启动准备 | project-manager | system-manager | 项目启动检查 |

#### 阶段1：核心开发 (T11-T20)

| 任务 | 负责人 | 协同角色 | 说明 |
|-----|-------|---------|-----|
| T11: 数据提取技能 | developer | data-scientist | 开发数据源连接技能 |
| T12: 数据转换技能 | data-scientist | math-professor | 开发数据转换技能 |
| T13: 数据加载技能 | developer | devops | 开发数据加载技能 |
| T14: 质量校验技能 | qa | analyst | 开发质量校验技能 |
| T15: 监控告警技能 | devops | master-mentor | 开发监控技能 |
| T16: API接口开发 | developer | tech-expert | 开发REST API |
| T17: 流程编排 | langchain-orchestrator | tech-expert | 设计DAG流程 |
| T18: 版本管理 | skill-manager | developer | 实现版本控制 |
| T19: 单元测试 | qa | developer | 编写单元测试 |
| T20: 集成测试 | qa | devops | 执行集成测试 |

#### 阶段2：系统优化 (T21-T30)

| 任务 | 负责人 | 协同角色 | 说明 |
|-----|-------|---------|-----|
| T21: 性能分析 | tech-expert | analyst | 分析性能瓶颈 |
| T22: 代码优化 | tech-expert | developer | 优化代码实现 |
| T23: 算法优化 | math-professor | data-scientist | 优化核心算法 |
| T24: 缓存策略 | tech-expert | devops | 设计缓存方案 |
| T25: 并行处理 | data-scientist | tech-expert | 实现并行执行 |
| T26: 容错设计 | tech-expert | devops | 设计容错机制 |
| T27: 数据压缩 | data-scientist | devops | 实现数据压缩 |
| T28: 安全加固 | tech-expert | system-manager | 安全审计 |
| T29: 文档完善 | humanities-scholar | developer | 完善技术文档 |
| T30: 代码评审 | master-mentor | tech-expert | 代码质量评审 |

#### 阶段3：部署发布 (T31-T40)

| 任务 | 负责人 | 协同角色 | 说明 |
|-----|-------|---------|-----|
| T31: 部署方案 | devops | project-manager | 制定部署计划 |
| T32: 灰度发布 | devops | qa | 执行灰度发布 |
| T33: 性能测试 | qa | analyst | 性能压测 |
| T34: 安全测试 | qa | tech-expert | 安全渗透测试 |
| T35: 用户培训 | learning-hacker | product-manager | 用户培训 |
| T36: 文档发布 | humanities-scholar | product-manager | 发布用户文档 |
| T37: 正式上线 | devops | system-manager | 正式上线 |
| T38: 上线验证 | qa | devops | 验证上线效果 |
| T39: 状态监控 | devops | master-mentor | 监控上线状态 |
| T40: 发布总结 | project-manager | system-manager | 发布总结报告 |

#### 阶段4：维护迭代 (T41-T45)

| 任务 | 负责人 | 协同角色 | 说明 |
|-----|-------|---------|-----|
| T41: 日常监控 | devops | master-mentor | 日常系统监控 |
| T42: 问题修复 | developer | qa | Bug修复 |
| T43: 技能更新 | skill-manager | data-scientist | 技能库更新 |
| T44: 性能优化 | tech-expert | analyst | 持续性能优化 |
| T45: 迭代规划 | project-manager | system-manager | 下一迭代规划 |

---

## 四、技能-角色交互流程

### 4.1 DAG协作模式

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ETL技能执行流程                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  user                                                              │
│    │                                                               │
│    ▼                                                               │
│  ┌─────────────┐                                                   │
│  │project-manager│ ──启动任务──► ┌───────────────────┐             │
│  └─────────────┘                 │system-manager     │             │
│                                  │ (权限验证)        │             │
│                                  └─────────┬─────────┘             │
│                                            │                       │
│         ┌──────────────────────────────────┼──────────────────┐    │
│         │                                  │                  │    │
│         ▼                                  ▼                  ▼    │
│  ┌─────────────┐                   ┌─────────────┐    ┌─────────────┐
│  │data-scientist│                   │developer    │    │tech-expert │
│  │ (数据提取)   │                   │ (代码实现)   │    │ (架构设计)  │
│  └──────┬──────┘                   └──────┬──────┘    └──────┬──────┘
│         │                                 │                  │       │
│         └──────────────────┬──────────────┴──────────────────┘       │
│                            │                                        │
│                            ▼                                        │
│                    ┌─────────────┐                                  │
│                    │qa           │                                  │
│                    │ (质量验证)   │                                  │
│                    └──────┬──────┘                                  │
│                           │                                         │
│                           ▼                                         │
│                    ┌─────────────┐                                  │
│                    │devops       │                                  │
│                    │ (部署监控)   │                                  │
│                    └─────────────┘                                  │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.2 技能调用权限检查流程

```
1. 用户请求执行技能
       │
       ▼
2. 获取用户角色
       │
       ▼
3. 检查技能-角色映射表
       │
       ▼ (有权限)
4. 执行技能
       │
       ▼
5. 返回结果
       │
       ▼ (无权限)
6. 返回403错误
       │
       ▼
7. 记录审计日志
```

---

## 五、映射表管理

### 5.1 映射表数据结构

```json
{
  "mapping_version": "v1.0",
  "last_updated": "2026-05-11T14:00:00Z",
  "mappings": [
    {
      "skill_id": "ETL-EX-01-01",
      "skill_name": "CSV文件读取",
      "allowed_roles": [
        {"role": "data-scientist", "permission": "full"},
        {"role": "developer", "permission": "full"},
        {"role": "analyst", "permission": "full"},
        {"role": "qa", "permission": "read"}
      ],
      "denied_roles": []
    },
    {
      "skill_id": "ETL-TR-01-01",
      "skill_name": "数据清洗",
      "allowed_roles": [
        {"role": "data-scientist", "permission": "full"},
        {"role": "tech-expert", "permission": "full"},
        {"role": "math-professor", "permission": "full"}
      ],
      "denied_roles": []
    }
  ]
}
```

### 5.2 权限类型定义

| 权限类型 | 说明 | 操作权限 |
|---------|------|---------|
| full | 完全权限 | 创建、读取、更新、删除 |
| write | 写入权限 | 创建、读取、更新 |
| read | 只读权限 | 仅读取 |
| deny | 拒绝访问 | 无任何权限 |

### 5.3 映射表更新流程

| 步骤 | 操作 | 负责人 | 说明 |
|-----|------|-------|-----|
| 1 | 提交变更申请 | 任何角色 | 提出映射变更需求 |
| 2 | 审核变更 | skill-manager | 审核变更合理性 |
| 3 | 验证影响 | tech-expert | 验证系统影响 |
| 4 | 审批 | system-manager | 最终审批 |
| 5 | 执行变更 | skill-manager | 更新映射表 |
| 6 | 通知发布 | project-manager | 通知相关角色 |
| 7 | 记录日志 | system-manager | 记录审计日志 |

---

## 六、API接口

### 6.1 获取角色权限

#### GET /api/v1/mapping/roles/{role_id}

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "role_id": "data-scientist",
    "role_name": "数据科学家",
    "permission_level": 3,
    "allowed_skills": [
      {"skill_id": "ETL-EX-01-01", "permission": "full"},
      {"skill_id": "ETL-TR-01-01", "permission": "full"},
      {"skill_id": "ETL-LD-01-01", "permission": "full"},
      {"skill_id": "ETL-QU-01-01", "permission": "full"},
      {"skill_id": "ETL-MO-01-01", "permission": "read"}
    ],
    "denied_skills": []
  }
}
```

### 6.2 获取技能权限

#### GET /api/v1/mapping/skills/{skill_id}

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "skill_id": "ETL-EX-01-01",
    "skill_name": "CSV文件读取",
    "category": "数据提取",
    "allowed_roles": [
      {"role_id": "data-scientist", "permission": "full"},
      {"role_id": "developer", "permission": "full"},
      {"role_id": "analyst", "permission": "full"}
    ],
    "denied_roles": ["learning-hacker", "humanities-scholar"]
  }
}
```

### 6.3 检查权限

#### POST /api/v1/mapping/check

**请求体**:
```json
{
  "role_id": "developer",
  "skill_id": "ETL-EX-01-01",
  "action": "execute"
}
```

**成功响应** (200 OK):
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "allowed": true,
    "permission": "full",
    "action": "execute"
  }
}
```

**失败响应** (403 Forbidden):
```json
{
  "code": 403,
  "message": "权限不足",
  "data": {
    "allowed": false,
    "role_id": "learning-hacker",
    "skill_id": "ETL-EX-01-01",
    "required_permission": "write",
    "actual_permission": "deny"
  }
}
```

---

## 七、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含19个角色与5大技能域的完整映射关系 | skill-manager + system-manager |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: skill-manager + system-manager  
**状态**: ✅ 完成

