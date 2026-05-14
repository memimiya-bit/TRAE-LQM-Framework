# 技能与Agents协同工作方案

**创建时间**: 2026-05-11
**核心原则**: 技术迭代不能以淘汰人为代价
**目标**: 实现技能库与20个角色的高效协同

---

## 一、现状分析

### 1.1 已有资源

| 资源 | 位置 | 说明 |
|-----|------|-----|
| 角色配置 | `06_配置文件/roles_config_v2.json` | 20个角色完整定义 |
| DAG引擎 | `04_自动化脚本/01_工作流引擎/dag_engine.py` | 任务调度引擎 |
| 飞书同步 | `04_自动化脚本/02_数据同步/feishu_sync.py` | 数据同步 |
| 角色管理器 | `role_manager.py` | 角色管理模块 |

### 1.2 待完善

- 技能库与角色的映射机制缺失
- 技能调用和协同工作流程未实现
- 技能注册、版本管理、依赖分析未自动化

---

## 二、技能库结构设计

### 2.1 技能分类体系

```
技能库 (skill_library/)
├── 01_技能元数据/              # 技能定义和元数据
│   ├── skill_registry.json     # 技能注册表
│   ├── skill_versions.json     # 版本历史
│   └── skill_dependencies.json # 依赖关系
├── 02_核心技能/                # 核心技术技能
│   ├── data_processing/        # 数据处理
│   ├── model_development/      # 模型开发
│   └── architecture_design/    # 架构设计
├── 03_业务技能/                # 业务领域技能
│   ├── business_analysis/      # 业务分析
│   ├── product_design/          # 产品设计
│   └── quality_assurance/       # 质量保证
├── 04_系统技能/                # 系统运维技能
│   ├── devops/                 # 运维自动化
│   ├── security/               # 安全加固
│   └── monitoring/             # 监控告警
└── 05_协作技能/                # 协作和流程技能
    ├── project_management/     # 项目管理
    ├── communication/          # 沟通协调
    └── knowledge_sharing/      # 知识共享
```

### 2.2 技能元数据标准

```json
{
  "skill_id": "skill_001",
  "skill_name": "数据清洗",
  "category": "data_processing",
  "level": "core",
  "owner_role": "data-scientist",
  "description": "对原始数据进行清洗、去重、格式转换",
  "core_functions": ["数据清洗", "去重处理", "格式转换"],
  "required_skills": ["skill_000", "skill_015"],
  "version": "1.2.0",
  "status": "active",
  "usage_count": 156,
  "success_rate": 0.98
}
```

---

## 三、技能-角色映射机制

### 3.1 映射原则

| 原则 | 说明 |
|-----|------|
| 核心拥有 | 每个技能有1个核心拥有角色 |
| 扩展使用 | 其他角色可以调用但不拥有 |
| 依赖追溯 | 技能依赖关系清晰可查 |
| 动态调整 | 支持按项目需求调整映射 |

### 3.2 角色技能矩阵

| 角色 | 核心技能(拥有) | 扩展技能(可调用) |
|-----|---------------|-----------------|
| **system-manager** | 系统协调, 资源调度 | 所有技能 |
| **skill-manager** | 技能注册, 版本管理, 依赖分析 | 技能培训 |
| **tech-expert** | 架构设计, 技术选型, 代码审查 | 开发实现, 测试 |
| **data-scientist** | 数据处理, 机器学习, 数据可视化 | 业务分析 |
| **langchain-orchestrator** | Agent编排, Prompt工程 | 工作流设计 |
| **devops** | CI/CD, 自动化部署 | 监控告警 |
| **project-manager** | 项目规划, 进度跟踪 | 风险管理 |
| **expert-biz-doctor** | 商业诊断, ROI评估 | 市场分析 |
| **learning-hacker** | 快速学习, 知识整合 | 培训材料制作 |
| **master-mentor** | 质量标准, 知识审核 | 代码审查 |
| **math-professor** | 知识图谱, 逻辑推理 | 图分析 |
| **memory-butler** | 记忆管理, 上下文追踪 | 知识关联 |
| **product-manager** | 产品规划, 需求分析 | 用户体验 |
| **humanities-scholar** | 语义理解, 文档分析 | 内容创作 |
| **trend-forecast** | 趋势分析, 预测模型 | 风险评估 |
| **developer** | 功能开发, 代码编写 | 技术文档 |
| **business** | 业务流程, 规则梳理 | 需求验证 |
| **qa** | 测试计划, 缺陷跟踪 | 质量报告 |
| **analyst** | 数据分析, 报告撰写 | 指标设计 |
| **wen-shi-expert** | 知识库架构, 分类体系 | 搜索优化 |

### 3.3 技能调用流程

```mermaid
sequenceDiagram
    participant Caller as 调用角色
    participant SM as SkillManager
    participant SK as 技能库
    participant Owner as 技能拥有者
    participant Log as 协作日志

    Caller->>SM: 请求调用技能
    SM->>SM: 验证权限
    SM->>SK: 查询技能元数据
    SK-->>SM: 返回技能信息
    SM->>Owner: 通知技能调用
    Owner->>Log: 记录调用事件
    SK-->>Caller: 提供技能服务
    Caller->>Log: 记录使用结果
```

---

## 四、协同工作流程

### 4.1 标准工作流程

```
┌─────────────────────────────────────────────────────────┐
│                    技能协同工作流                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  1️⃣ 任务分解                                             │
│     └─→ system-manager 规划任务                          │
│                                                          │
│  2️⃣ 技能匹配                                             │
│     └─→ skill-manager 匹配技能与角色                      │
│                                                          │
│  3️⃣ 角色执行                                             │
│     └─→ 各角色调用核心技能执行任务                        │
│                                                          │
│  4️⃣ 协作支持                                             │
│     └─→ 扩展角色提供辅助技能                             │
│                                                          │
│  5️⃣ 质量把控                                             │
│     └─→ master-mentor + qa 质量验证                      │
│                                                          │
│  6️⃣ 结果归档                                             │
│     └─→ memory-butler 记录上下文                         │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### 4.2 技能协作示例：ETL数据处理项目

```mermaid
graph TD
    subgraph 规划阶段
        sm[system-manager<br/>全局规划] --> pm[project-manager<br/>任务分解]
        pm --> bm[skill-manager<br/>技能匹配]
    end

    subgraph 执行阶段
        bm --> ds[data-scientist<br/>数据处理]
        ds --> td[tech-expert<br/>架构设计]
        td --> dev[developer<br/>开发实现]
        dev --> qa[qa<br/>测试验证]
    end

    subgraph 支持阶段
        ds -.支持.-> td
        td -.支持.-> dev
        lh[learning-hacker<br/>学习支持] -.-> ds
        mm[memory-butler<br/>记忆管理] -.-> all[所有角色]
    end

    subgraph 收尾阶段
        qa --> mq[master-mentor<br/>质量审核]
        mq --> kb[wen-shi-expert<br/>知识归档]
        kb --> end[项目完成]
    end

    style sm fill:#ff6b6b
    style ds fill:#45b7d1
    style td fill:#4ecdc4
    style qa fill:#fd79a8
    style mm fill:#fdcb6e
```

### 4.3 重叠领域的协作分工

#### 知识图谱领域（4角色）

```mermaid
graph LR
    subgraph 知识图谱构建
        mp[math-professor<br/>技术实现] --> |算法支撑| ws[wen-shi-expert<br/>架构设计]
        ws --> |知识资产| mb[memory-butler<br/>用户应用]
        mb --> |学习整合| lh[learning-hacker<br/>持续迭代]
    end

    style mp fill:#f9d71c
    style ws fill:#3498db
    style mb fill:#2ecc71
    style lh fill:#9b59b6
```

#### 质量保证领域（3角色）

```mermaid
graph LR
    subgraph 质量防线
        qa[qa<br/>功能测试] --> |第一道| te[tech-expert<br/>技术质量]
        te --> |第二道| mm[master-mentor<br/>知识质量]
    end

    style qa fill:#e74c3c
    style te fill:#3498db
    style mm fill:#2ecc71
```

---

## 五、配置文件更新

### 5.1 技能注册表 skill_registry.json

```json
{
  "version": "1.0",
  "skills": [
    {
      "skill_id": "skill_data_cleaning",
      "skill_name": "数据清洗",
      "owner_role": "data-scientist",
      "supported_roles": ["data-scientist", "analyst"],
      "core_functions": ["去重处理", "缺失值填充", "格式转换"],
      "dependencies": ["skill_data_collection"],
      "version": "1.0.0"
    },
    {
      "skill_id": "skill_arch_design",
      "skill_name": "架构设计",
      "owner_role": "tech-expert",
      "supported_roles": ["tech-expert", "developer"],
      "core_functions": ["系统架构", "技术选型", "性能优化"],
      "dependencies": ["skill_code_review"],
      "version": "1.2.0"
    }
  ]
}
```

### 5.2 角色-技能映射 role_skill_mapping.json

```json
{
  "version": "1.0",
  "mappings": {
    "system-manager": {
      "core_skills": ["skill_coordination", "skill_resource_dispatch"],
      "extended_skills": ["*"],
      "can_invoke_all": true
    },
    "skill-manager": {
      "core_skills": [
        "skill_registry",
        "skill_version_control",
        "skill_dependency_analysis",
        "skill_quality_audit"
      ],
      "extended_skills": ["skill_training"],
      "can_invoke_all": false
    },
    "tech-expert": {
      "core_skills": [
        "skill_arch_design",
        "skill_tech_selection",
        "skill_code_review",
        "skill_performance"
      ],
      "extended_skills": ["skill_development", "skill_testing"],
      "can_invoke_all": false
    }
  }
}
```

---

## 六、实施计划

### 阶段1：基础建设（1周）

| 任务 | 负责人 | 输出 |
|-----|-------|-----|
| 创建技能库目录结构 | skill-manager | 目录结构 |
| 定义技能元数据标准 | skill-manager + tech-expert | JSON Schema |
| 实现技能注册API | developer + devops | 技能注册系统 |

### 阶段2：映射配置（1周）

| 任务 | 负责人 | 输出 |
|-----|-------|-----|
| 完善角色-技能映射 | skill-manager | 映射配置 |
| 实现技能调用引擎 | developer | 调用模块 |
| 编写协同工作文档 | master-mentor | 使用指南 |

### 阶段3：测试验证（1周）

| 任务 | 负责人 | 输出 |
|-----|-------|-----|
| ETL项目协同测试 | project-manager | 测试报告 |
| 飞书数据同步验证 | data-scientist | 同步报告 |
| 协作流程优化 | system-manager | 优化方案 |

---

## 七、预期效果

| 指标 | 当前 | 预期 |
|-----|------|-----|
| 技能调用成功率 | N/A | ≥95% |
| 角色协作效率 | 模糊 | 明确分工 |
| 技能复用率 | 低 | ≥70% |
| 知识传承度 | 分散 | 系统化 |

---

**方案版本**: v1.0
**创建日期**: 2026-05-11
**核心理念**: 每个角色都能发挥独特价值，协作创造增量
