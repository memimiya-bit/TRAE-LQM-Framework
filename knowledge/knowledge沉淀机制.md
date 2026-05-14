# 知识沉淀和共享机制

## 概述

LQM微服务框架的知识沉淀和共享机制旨在帮助智能体积累经验、学习最佳实践、避免重复犯错，实现持续进化和知识复用。

---

## 4.1 经验知识库

### 核心类图

```mermaid
classDiagram
    class Experience {
        +str skill_name
        +Dict context
        +Dict outcome
        +datetime timestamp
        +bool success
        +float performance_score
        +to_dict() Dict
    }

    class KnowledgeRepository {
        +Path storage_path
        +List~Experience~ experiences
        +Dict best_practices
        +Dict failure_cases
        +Dict skill_templates
        +add_experience(Experience)
        +create_skill_template(str, Dict)
        +search_similar_experiences(Dict, str, int)
        +save_to_disk()
        +load_from_disk()
    }

    class ExperienceCollector {
        +KnowledgeRepository knowledge_repo
        +record_success(str, Dict, Dict, Dict)
        +record_failure(str, Dict, List, Dict)
        +get_recommendations(str, Dict)
    }

    KnowledgeRepository --> Experience
    ExperienceCollector --> KnowledgeRepository
```

### Experience（经验记录）

```python
class Experience:
    """经验记录"""

    def __init__(self, skill_name: str, context: Dict[str, Any],
                 outcome: Dict[str, Any], timestamp: datetime):
        self.skill_name = skill_name
        self.context = context
        self.outcome = outcome
        self.timestamp = timestamp
        self.success = outcome.get('success', False)
        self.performance_score = outcome.get('performance_score', 0)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'skill_name': self.skill_name,
            'context': self.context,
            'outcome': self.outcome,
            'timestamp': self.timestamp.isoformat(),
            'success': self.success,
            'performance_score': self.performance_score
        }
```

### KnowledgeRepository（知识仓库）

```python
class KnowledgeRepository:
    """知识仓库"""

    def __init__(self, storage_path: str = "./knowledge_base"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)

        self.experiences: List[Experience] = []
        self.best_practices: Dict[str, List[Dict[str, Any]]] = {}
        self.failure_cases: Dict[str, List[Dict[str, Any]]] = {}
        self.skill_templates: Dict[str, Dict[str, Any]] = {}
```

---

## 4.2 自动分类机制

### 分类规则

| 条件 | 分类 | 阈值 |
|------|------|------|
| `success=True` 且 `performance_score > 0.8` | 最佳实践 | Best Practice |
| `success=False` 或 `performance_score < 0.5` | 失败案例 | Failure Case |

### 自动分类流程

```mermaid
flowchart TD
    A[新经验添加] --> B{success?}
    B -->|True| C{performance_score > 0.8?}
    B -->|False| D[失败案例]
    C -->|True| E[最佳实践]
    C -->|False| F[普通经验]
    E --> G[知识仓库]
    D --> G
    F --> G
```

---

## 4.3 失败分析引擎

### _analyze_failure 方法

```python
def _analyze_failure(self, experience: Experience) -> Dict[str, Any]:
    """分析失败原因"""
    errors = experience.outcome.get('errors', [])
    return {
        'error_count': len(errors),
        'common_patterns': self._find_common_patterns(errors),
        'suggested_fixes': self._suggest_fixes(errors)
    }
```

### 错误模式识别

| 模式 | 关键词 | 修复建议 |
|------|--------|----------|
| timeout | timeout, 超时, timed out | 增加超时时间或实现重试机制 |
| connection | connection, 连接, refused | 检查网络连接和服务端状态 |
| validation | validation, 验证, invalid | 添加输入验证和数据清洗 |
| permission | permission, 权限, denied | 检查权限配置和访问控制 |
| resource | resource, 资源, memory | 优化资源使用或增加资源配置 |

---

## 4.4 技能模板

### create_skill_template 方法

```python
def create_skill_template(self, skill_name: str, base_config: Dict[str, Any]):
    """创建技能模板"""
    template = {
        'skill_name': skill_name,
        'base_config': base_config,
        'recommended_practices': self._get_recommended_practices(skill_name),
        'common_pitfalls': self._get_common_pitfalls(skill_name),
        'version': '1.0.0',
        'created_at': datetime.now()
    }
    self.skill_templates[skill_name] = template
    return template
```

### 模板结构

```json
{
  "skill_name": "etl_pipeline",
  "base_config": {
    "batch_size": 1000,
    "retry_times": 3
  },
  "recommended_practices": [...],
  "common_pitfalls": ["timeout", "memory"],
  "version": "1.0.0",
  "created_at": "2024-01-01T00:00:00"
}
```

---

## 4.5 相似经验搜索

### _calculate_similarity 方法

```python
def _calculate_similarity(self, context1: Dict[str, Any],
                         context2: Dict[str, Any]) -> float:
    """计算上下文相似度"""
    common_keys = set(context1.keys()) & set(context2.keys())
    if not common_keys:
        return 0.0

    matches = sum(1 for key in common_keys
                  if context1[key] == context2[key])

    return matches / len(common_keys)
```

### 搜索流程

```mermaid
flowchart LR
    A[查询上下文] --> B[遍历所有经验]
    B --> C{skill_name匹配?}
    C -->|是| D[计算相似度]
    C -->|否| B
    D --> E[排序取Top-K]
    E --> F[返回相似经验]
```

---

## 4.6 经验收集器

### ExperienceCollector

```python
class ExperienceCollector:
    """经验收集器 - 用于自动收集智能体经验"""

    def __init__(self, knowledge_repo: KnowledgeRepository):
        self.knowledge_repo = knowledge_repo

    def record_success(self, skill_name: str, context: Dict[str, Any],
                      outcome: Dict[str, Any], metadata: Dict[str, Any] = None):
        """记录成功经验"""
        outcome_with_result = {
            **outcome,
            'success': True,
            'performance_score': outcome.get('performance_score', 0.9)
        }
        experience = Experience(skill_name, context, outcome_with_result)
        self.knowledge_repo.add_experience(experience)

    def record_failure(self, skill_name: str, context: Dict[str, Any],
                      errors: List[str], metadata: Dict[str, Any] = None):
        """记录失败经验"""
        outcome_with_result = {
            'success': False,
            'performance_score': 0.0,
            'errors': errors
        }
        experience = Experience(skill_name, context, outcome_with_result)
        self.knowledge_repo.add_experience(experience)
```

---

## 4.7 持久化存储

### 存储结构

```
knowledge_base/
├── experiences.json       # 所有经验记录
├── best_practices.json   # 最佳实践库
├── failure_cases.json    # 失败案例库
└── skill_templates.json  # 技能模板库
```

### save_to_disk 方法

```python
def save_to_disk(self):
    """保存到磁盘"""
    with open(self.storage_path / "experiences.json", 'w') as f:
        json.dump([exp.to_dict() for exp in self.experiences], f, indent=2)

    with open(self.storage_path / "best_practices.json", 'w') as f:
        json.dump(self.best_practices, f, indent=2)

    with open(self.storage_path / "failure_cases.json", 'w') as f:
        json.dump(self.failure_cases, f, indent=2)

    with open(self.storage_path / "skill_templates.json", 'w') as f:
        json.dump(self.skill_templates, f, indent=2)
```

---

## 4.8 使用示例

### 基础用法

```python
from knowledge import KnowledgeRepository, ExperienceCollector
from datetime import datetime

# 创建知识仓库
repo = KnowledgeRepository('./my_knowledge_base')

# 创建经验收集器
collector = ExperienceCollector(repo)

# 记录成功经验
collector.record_success(
    skill_name='data_processing',
    context={'data_size': 'large', 'format': 'json'},
    outcome={'records_processed': 10000, 'performance_score': 0.95}
)

# 记录失败经验
collector.record_failure(
    skill_name='data_processing',
    context={'data_size': 'huge', 'format': 'xml'},
    errors=['timeout error', 'memory exceeded']
)

# 获取推荐
recommendations = collector.get_recommendations(
    skill_name='data_processing',
    current_context={'data_size': 'large', 'format': 'json'}
)
print(recommendations)

# 保存到磁盘
repo.save_to_disk()
```

### 创建技能模板

```python
# 为ETL技能创建模板
template = repo.create_skill_template(
    skill_name='etl_pipeline',
    base_config={
        'batch_size': 1000,
        'retry_times': 3,
        'timeout': 60
    }
)
print(f"Created template: {template['skill_name']}")
print(f"Recommended practices: {template['recommended_practices']}")
print(f"Common pitfalls: {template['common_pitfalls']}")
```

---

## 4.9 知识统计

```python
def get_statistics(self) -> Dict[str, Any]:
    """获取知识库统计信息"""
    return {
        'total_experiences': len(self.experiences),
        'successful_experiences': len([e for e in self.experiences if e.success]),
        'failed_experiences': len([e for e in self.experiences if not e.success]),
        'skills_with_best_practices': len(self.best_practices),
        'skills_with_failures': len(self.failure_cases),
        'total_templates': len(self.skill_templates),
        'average_performance': sum(e.performance_score for e in self.experiences) / len(self.experiences) if self.experiences else 0
    }
```

---

## 总结

| 功能 | 描述 |
|------|------|
| 经验记录 | 自动追踪智能体的成功和失败经验 |
| 自动分类 | 根据成功率和性能评分自动分类到最佳实践或失败案例 |
| 失败分析 | 识别错误模式并提供修复建议 |
| 技能模板 | 聚合最佳实践和常见陷阱，快速创建新技能 |
| 相似搜索 | 基于上下文相似度检索历史经验 |
| 持久化 | 自动保存和加载知识库 |
