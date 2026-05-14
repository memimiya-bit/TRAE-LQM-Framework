
# ETL技能元数据标准文档

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: tech-expert + skill-manager
&gt; **状态**: 📝 编写中

---

## 一、元数据标准概述

### 1.1 标准目标

| 目标 | 说明 |
|-----|------|
| **统一规范** | 为所有ETL技能定义统一的元数据格式 |
| **可查询性** | 支持技能的快速检索和定位 |
| **可管理性** | 支持技能的版本管理和生命周期管理 |
| **可扩展性** | 支持未来技能属性的扩展 |
| **互操作性** | 支持不同系统之间的技能数据交换 |

### 1.2 设计原则

| 原则 | 说明 |
|-----|------|
| **最小化** | 只定义必要的核心字段 |
| **灵活性** | 支持可选字段和扩展字段 |
| **版本化** | 支持元数据格式的版本演进 |
| **标准化** | 使用JSON Schema进行严格校验 |

---

## 二、元数据JSON Schema

### 2.1 完整Schema定义

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "ETL技能元数据标准",
  "description": "ETL技能库中技能的元数据定义标准",
  "type": "object",
  "version": "v1.0",
  "required": [
    "skill_id",
    "skill_name",
    "version",
    "category",
    "tier",
    "pipeline_phase",
    "description",
    "owner",
    "status"
  ],
  "properties": {
    "skill_id": {
      "type": "string",
      "description": "技能唯一标识符，格式：ETL-{域}-{类别}-{序号}",
      "pattern": "^ETL-[A-Z]{2}-[0-9]{2}-[0-9]{2}$",
      "examples": ["ETL-EX-01-01", "ETL-TR-02-03"]
    },
    "skill_name": {
      "type": "string",
      "description": "技能中文名称",
      "maxLength": 100
    },
    "version": {
      "type": "string",
      "description": "技能版本号，遵循Semantic Versioning",
      "pattern": "^v[0-9]+\\.[0-9]+\\.[0-9]+$",
      "examples": ["v1.0.0", "v2.1.3"]
    },
    "category": {
      "type": "string",
      "description": "技能类别",
      "enum": [
        "数据提取",
        "数据转换",
        "数据加载",
        "数据质量",
        "数据监控"
      ]
    },
    "tier": {
      "type": "string",
      "description": "技能层级",
      "enum": ["L1", "L2", "L3", "L4"],
      "examples": ["L1", "L3"]
    },
    "pipeline_phase": {
      "type": "string",
      "description": "对应的T1-T45流水线阶段",
      "pattern": "^T[0-9]+(-T[0-9]+)?$",
      "examples": ["T1-T10", "T21-T30"]
    },
    "description": {
      "type": "string",
      "description": "技能详细描述",
      "maxLength": 1000
    },
    "owner": {
      "type": "string",
      "description": "技能负责人（Agent角色名）",
      "enum": [
        "system-manager",
        "skill-manager",
        "tech-expert",
        "data-scientist",
        "devops",
        "langchain-orchestrator",
        "project-manager",
        "developer",
        "qa",
        "master-mentor",
        "analyst",
        "expert-biz-doctor",
        "learning-hacker",
        "humanities-scholar",
        "trend-forecast",
        "memory-butler",
        "math-professor",
        "product-manager",
        "business",
        "wen-shi-expert"
      ]
    },
    "status": {
      "type": "string",
      "description": "技能状态",
      "enum": ["draft", "active", "deprecated", "archived"],
      "default": "draft"
    },
    "tags": {
      "type": "array",
      "description": "技能标签，用于分类和检索",
      "items": {
        "type": "string",
        "maxLength": 50
      },
      "maxItems": 20
    },
    "dependencies": {
      "type": "array",
      "description": "依赖的技能ID列表",
      "items": {
        "type": "string",
        "pattern": "^ETL-[A-Z]{2}-[0-9]{2}-[0-9]{2}$"
      }
    },
    "inputs": {
      "type": "array",
      "description": "技能输入参数定义",
      "items": {
        "type": "object",
        "required": ["name", "type", "description"],
        "properties": {
          "name": {"type": "string"},
          "type": {"type": "string"},
          "description": {"type": "string"},
          "required": {"type": "boolean", "default": true}
        }
      }
    },
    "outputs": {
      "type": "array",
      "description": "技能输出定义",
      "items": {
        "type": "object",
        "required": ["name", "type", "description"],
        "properties": {
          "name": {"type": "string"},
          "type": {"type": "string"},
          "description": {"type": "string"}
        }
      }
    },
    "metrics": {
      "type": "object",
      "description": "技能性能指标",
      "properties": {
        "success_rate": {"type": "number", "minimum": 0, "maximum": 1},
        "avg_execution_time": {"type": "string"},
        "usage_count": {"type": "integer", "minimum": 0},
        "rating": {"type": "number", "minimum": 0, "maximum": 5}
      }
    },
    "documentation": {
      "type": "object",
      "description": "文档链接",
      "properties": {
        "readme": {"type": "string", "format": "uri"},
        "examples": {"type": "string", "format": "uri"},
        "api_docs": {"type": "string", "format": "uri"}
      }
    },
    "created_at": {
      "type": "string",
      "description": "创建时间",
      "format": "date-time"
    },
    "updated_at": {
      "type": "string",
      "description": "最后更新时间",
      "format": "date-time"
    },
    "last_used_at": {
      "type": "string",
      "description": "最后使用时间",
      "format": "date-time"
    },
    "extensions": {
      "type": "object",
      "description": "扩展字段，用于存储自定义属性",
      "additionalProperties": true
    }
  }
}
```

---

## 三、元数据字段说明

### 3.1 核心字段（必填）

| 字段名 | 类型 | 说明 | 示例 |
|-------|------|-----|-----|
| **skill_id** | string | 技能唯一标识，遵循编码规范 | ETL-EX-01-01 |
| **skill_name** | string | 技能中文名称 | 数据源识别 |
| **version** | string | 版本号，SemVer格式 | v1.0.0 |
| **category** | string | 技能类别（5选1） | 数据提取 |
| **tier** | string | 技能层级（L1-L4） | L2 |
| **pipeline_phase** | string | T1-T45流水线阶段 | T1-T10 |
| **description** | string | 技能详细描述 | 识别并分析各类数据源 |
| **owner** | string | 负责人Agent角色 | data-scientist |
| **status** | string | 技能状态 | active |

### 3.2 扩展字段（可选）

| 字段名 | 类型 | 说明 | 示例 |
|-------|------|-----|-----|
| **tags** | array | 标签列表 | ["数据库", "JDBC"] |
| **dependencies** | array | 依赖技能ID列表 | ["ETL-EX-02-01"] |
| **inputs** | array | 输入参数定义 | 见下文 |
| **outputs** | array | 输出定义 | 见下文 |
| **metrics** | object | 性能指标 | 见下文 |
| **documentation** | object | 文档链接 | 见下文 |
| **created_at** | string | 创建时间 | 2026-05-11T09:00:00Z |
| **updated_at** | string | 更新时间 | 2026-05-11T10:00:00Z |
| **last_used_at** | string | 最后使用时间 | 2026-05-11T11:00:00Z |
| **extensions** | object | 自定义扩展字段 | 按需添加 |

### 3.3 输入/输出字段结构

```json
{
  "inputs": [
    {
      "name": "参数名称",
      "type": "数据类型",
      "description": "参数说明",
      "required": true
    }
  ],
  "outputs": [
    {
      "name": "输出名称",
      "type": "数据类型",
      "description": "输出说明"
    }
  ]
}
```

### 3.4 指标字段结构

```json
{
  "metrics": {
    "success_rate": 0.95,      // 成功率 (0-1)
    "avg_execution_time": "5s", // 平均执行时间
    "usage_count": 100,        // 使用次数
    "rating": 4.5              // 用户评分 (0-5)
  }
}
```

### 3.5 文档链接结构

```json
{
  "documentation": {
    "readme": "https://example.com/skill/readme",
    "examples": "https://example.com/skill/examples",
    "api_docs": "https://example.com/skill/api"
  }
}
```

---

## 四、元数据示例

### 4.1 完整示例（数据提取技能）

```json
{
  "skill_id": "ETL-EX-02-01",
  "skill_name": "数据库连接",
  "version": "v1.0.0",
  "category": "数据提取",
  "tier": "L1",
  "pipeline_phase": "T1-T10",
  "description": "建立与各类数据库的连接，支持MySQL、PostgreSQL、Oracle等主流数据库",
  "owner": "developer",
  "status": "active",
  "tags": ["数据库", "JDBC", "连接池"],
  "dependencies": [],
  "inputs": [
    {
      "name": "connection_string",
      "type": "string",
      "description": "数据库连接字符串",
      "required": true
    },
    {
      "name": "username",
      "type": "string",
      "description": "数据库用户名",
      "required": true
    },
    {
      "name": "password",
      "type": "string",
      "description": "数据库密码",
      "required": true
    },
    {
      "name": "connection_pool_size",
      "type": "integer",
      "description": "连接池大小",
      "required": false
    }
  ],
  "outputs": [
    {
      "name": "connection",
      "type": "Connection",
      "description": "数据库连接对象"
    }
  ],
  "metrics": {
    "success_rate": 0.98,
    "avg_execution_time": "2s",
    "usage_count": 500,
    "rating": 4.7
  },
  "documentation": {
    "readme": "https://etl-skill-library.com/ETL-EX-02-01/readme",
    "examples": "https://etl-skill-library.com/ETL-EX-02-01/examples",
    "api_docs": "https://etl-skill-library.com/ETL-EX-02-01/api"
  },
  "created_at": "2026-05-10T08:00:00Z",
  "updated_at": "2026-05-11T10:30:00Z",
  "last_used_at": "2026-05-11T09:45:00Z",
  "extensions": {
    "supported_databases": ["MySQL", "PostgreSQL", "Oracle", "SQL Server"],
    "driver_version": "8.0.33"
  }
}
```

### 4.2 简化示例（数据转换技能）

```json
{
  "skill_id": "ETL-TR-01-01",
  "skill_name": "缺失值处理",
  "version": "v1.1.0",
  "category": "数据转换",
  "tier": "L1",
  "pipeline_phase": "T11-T20",
  "description": "识别和处理数据中的缺失值，支持多种填充策略",
  "owner": "data-scientist",
  "status": "active",
  "tags": ["数据清洗", "缺失值", "填充"],
  "dependencies": ["ETL-EX-02-03"],
  "inputs": [
    {
      "name": "data",
      "type": "DataFrame",
      "description": "输入数据集",
      "required": true
    },
    {
      "name": "strategy",
      "type": "string",
      "description": "填充策略：mean/median/mode/constant",
      "required": true
    }
  ],
  "outputs": [
    {
      "name": "cleaned_data",
      "type": "DataFrame",
      "description": "处理后的数据集"
    }
  ],
  "metrics": {
    "success_rate": 0.99,
    "avg_execution_time": "1s",
    "usage_count": 800,
    "rating": 4.8
  },
  "created_at": "2026-05-08T14:00:00Z",
  "updated_at": "2026-05-11T09:00:00Z",
  "last_used_at": "2026-05-11T10:00:00Z"
}
```

### 4.3 质量评估技能示例

```json
{
  "skill_id": "ETL-QU-02-04",
  "skill_name": "质量评分计算",
  "version": "v2.0.0",
  "category": "数据质量",
  "tier": "L3",
  "pipeline_phase": "T21-T30",
  "description": "综合计算数据质量分数，包括完整性、准确性、一致性等多个维度",
  "owner": "analyst",
  "status": "active",
  "tags": ["质量评估", "评分", "多维度"],
  "dependencies": ["ETL-QU-02-01", "ETL-QU-02-02", "ETL-QU-02-03"],
  "inputs": [
    {
      "name": "data",
      "type": "DataFrame",
      "description": "待评估数据集",
      "required": true
    },
    {
      "name": "weights",
      "type": "object",
      "description": "各维度权重配置",
      "required": false
    }
  ],
  "outputs": [
    {
      "name": "quality_score",
      "type": "number",
      "description": "综合质量分数 (0-100)"
    },
    {
      "name": "dimension_scores",
      "type": "object",
      "description": "各维度得分详情"
    }
  ],
  "metrics": {
    "success_rate": 0.97,
    "avg_execution_time": "8s",
    "usage_count": 200,
    "rating": 4.6
  },
  "created_at": "2026-05-05T10:00:00Z",
  "updated_at": "2026-05-11T11:00:00Z",
  "last_used_at": "2026-05-11T08:30:00Z"
}
```

---

## 五、元数据管理规范

### 5.1 版本管理规则

| 版本变更类型 | 版本号变更 | 说明 |
|------------|----------|-----|
| 重大变更 | vX+1.0.0 | API不兼容、功能重构 |
| 功能新增 | vX.Y+1.0 | 新增功能、向后兼容 |
| Bug修复 | vX.Y.Z+1 | 修复问题、向后兼容 |

### 5.2 状态流转规则

```
draft（草稿）
    ↓ 审核通过
active（活跃）
    ↓ 新版本发布
    ↓ 或标记为废弃
deprecated（废弃）
    ↓ 清理归档
archived（归档）
```

### 5.3 元数据存储规范

| 存储层级 | 说明 | 存储位置 |
|---------|-----|---------|
| 热层（Cache） | 活跃技能元数据 | D:\技能库\缓存 |
| 温层（Processing） | 常用技能元数据 | E:\技能库\处理 |
| 冷层（Archive） | 归档技能元数据 | F:\技能库\归档 |

### 5.4 元数据更新流程

```
1. 提交元数据变更请求
   ↓
2. 技能负责人审核
   ↓
3. 自动化校验（Schema验证）
   ↓
4. 更新技能库
   ↓
5. 同步到各存储层
   ↓
6. 记录变更日志
```

---

## 六、元数据校验规则

### 6.1 必检规则

| 规则 | 说明 | 校验方式 |
|-----|------|---------|
| **技能ID格式** | 必须符合ETL-{域}-{类别}-{序号} | 正则表达式 |
| **版本号格式** | 必须符合SemVer规范 | 正则表达式 |
| **必填字段** | 核心字段不能为空 | JSON Schema |
| **状态值** | 必须是draft/active/deprecated/archived | 枚举校验 |
| **负责人角色** | 必须是有效的Agent角色 | 枚举校验 |

### 6.2 建议规则

| 规则 | 说明 | 校验方式 |
|-----|------|---------|
| **描述长度** | 描述不应超过1000字符 | 长度检查 |
| **标签数量** | 标签不应超过20个 | 数量检查 |
| **依赖循环** | 不能存在循环依赖 | 图遍历检测 |
| **时间格式** | 时间必须符合ISO 8601 | 格式校验 |

---

## 七、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，定义完整的元数据Schema和字段说明 | tech-expert + skill-manager |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: tech-expert + skill-manager  
**状态**: ✅ 完成

