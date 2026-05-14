"""LQM微服务框架知识库模块"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Set


class KnowledgeBase:
    """知识库管理类"""

    def __init__(self, knowledge_dir: str = None):
        if knowledge_dir is None:
            self.knowledge_dir = os.path.dirname(__file__)
        else:
            self.knowledge_dir = knowledge_dir

    def load_knowledge(self, path: str) -> dict:
        """加载知识文件"""
        full_path = os.path.join(self.knowledge_dir, path)
        with open(full_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def load_core_architecture(self) -> dict:
        """加载核心架构知识"""
        return self.load_knowledge('core_architecture/microservice_architecture.json')

    def load_service_split_strategy(self) -> dict:
        """加载服务拆分策略"""
        return self.load_knowledge('core_architecture/service_split_strategy.json')

    def load_service_governance(self) -> dict:
        """加载服务治理机制"""
        return self.load_knowledge('core_architecture/service_governance.json')

    def load_lqm_database(self) -> dict:
        """加载LQM数据库知识"""
        return self.load_knowledge('data_management/lqm_database.json')

    def load_knowledge_graph_storage(self) -> dict:
        """加载知识图谱存储知识"""
        return self.load_knowledge('data_management/knowledge_graph_storage.json')

    def load_ai_capabilities(self) -> dict:
        """加载AI能力知识"""
        return self.load_knowledge('ai_integration/ai_capabilities.json')

    def load_runtime_environment(self) -> dict:
        """加载运行时环境知识"""
        return self.load_knowledge('runtime/runtime_environment.json')

    def load_security_governance(self) -> dict:
        """加载安全治理知识"""
        return self.load_knowledge('security/security_governance.json')

    def load_core_relationships(self) -> dict:
        """加载核心实体关系"""
        return self.load_knowledge('relationships/core_relationships.json')

    def load_entity_types(self) -> dict:
        """加载实体类型定义"""
        return self.load_knowledge('metadata/entity_types.json')

    def load_relation_types(self) -> dict:
        """加载关系类型定义"""
        return self.load_knowledge('metadata/relation_types.json')

    def load_update_mechanism(self) -> dict:
        """加载动态更新机制"""
        return self.load_knowledge('dynamic_update/update_mechanism.json')

    def load_operations_knowledge(self) -> dict:
        """加载运维知识"""
        return self.load_knowledge('operations/operations_knowledge.json')

    def search_knowledge(self, query: str) -> list:
        """搜索知识（简单匹配）"""
        results = []
        for root, dirs, files in os.walk(self.knowledge_dir):
            for file in files:
                if file.endswith('.json'):
                    try:
                        full_path = os.path.join(root, file)
                        with open(full_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            if query.lower() in json.dumps(data).lower():
                                results.append({
                                    'path': os.path.relpath(full_path, self.knowledge_dir),
                                    'content': data
                                })
                    except Exception:
                        pass
        return results


class Experience:
    """经验记录"""

    def __init__(self, skill_name: str, context: Dict[str, Any],
                 outcome: Dict[str, Any], timestamp: datetime = None):
        self.skill_name = skill_name
        self.context = context
        self.outcome = outcome
        self.timestamp = timestamp or datetime.now()
        self.success = outcome.get('success', False)
        self.performance_score = outcome.get('performance_score', 0)
        self.tags = outcome.get('tags', [])
        self.metadata = outcome.get('metadata', {})

    def to_dict(self) -> Dict[str, Any]:
        return {
            'skill_name': self.skill_name,
            'context': self.context,
            'outcome': self.outcome,
            'timestamp': self.timestamp.isoformat(),
            'success': self.success,
            'performance_score': self.performance_score,
            'tags': self.tags,
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Experience':
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        return cls(
            skill_name=data['skill_name'],
            context=data['context'],
            outcome=data['outcome'],
            timestamp=timestamp
        )


class KnowledgeRepository:
    """知识仓库"""

    def __init__(self, storage_path: str = None):
        if storage_path is None:
            self.storage_path = Path(__file__).parent / "knowledge_base"
        else:
            self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True, parents=True)

        self.experiences: List[Experience] = []
        self.best_practices: Dict[str, List[Dict[str, Any]]] = {}
        self.failure_cases: Dict[str, List[Dict[str, Any]]] = {}
        self.skill_templates: Dict[str, Dict[str, Any]] = {}

        self._load_from_disk()

    def add_experience(self, experience: Experience):
        """添加经验"""
        self.experiences.append(experience)

        if experience.success and experience.performance_score > 0.8:
            self._add_to_best_practices(experience)
        elif not experience.success or experience.performance_score < 0.5:
            self._add_to_failure_cases(experience)

    def _add_to_best_practices(self, experience: Experience):
        """添加到最佳实践"""
        skill_name = experience.skill_name
        if skill_name not in self.best_practices:
            self.best_practices[skill_name] = []

        self.best_practices[skill_name].append({
            'context': experience.context,
            'outcome': experience.outcome,
            'timestamp': experience.timestamp,
            'performance_score': experience.performance_score
        })

    def _add_to_failure_cases(self, experience: Experience):
        """添加到失败案例"""
        skill_name = experience.skill_name
        if skill_name not in self.failure_cases:
            self.failure_cases[skill_name] = []

        self.failure_cases[skill_name].append({
            'context': experience.context,
            'outcome': experience.outcome,
            'timestamp': experience.timestamp,
            'error_analysis': self._analyze_failure(experience)
        })

    def _analyze_failure(self, experience: Experience) -> Dict[str, Any]:
        """分析失败原因"""
        errors = experience.outcome.get('errors', [])
        return {
            'error_count': len(errors),
            'common_patterns': self._find_common_patterns(errors),
            'suggested_fixes': self._suggest_fixes(errors)
        }

    def _find_common_patterns(self, errors: List[str]) -> List[str]:
        """查找常见错误模式"""
        patterns = []
        error_keywords = {
            'timeout': ['timeout', '超时', 'timed out'],
            'connection': ['connection', '连接', 'refused', '无法连接'],
            'validation': ['validation', '验证', 'invalid', '无效'],
            'permission': ['permission', '权限', 'denied', '拒绝'],
            'resource': ['resource', '资源', 'memory', '内存', 'disk', '磁盘']
        }

        error_text = ' '.join(str(e).lower() for e in errors)
        for pattern_name, keywords in error_keywords.items():
            if any(kw.lower() in error_text for kw in keywords):
                patterns.append(pattern_name)

        return patterns

    def _suggest_fixes(self, errors: List[str]) -> List[str]:
        """建议修复方案"""
        fixes = []
        error_text = ' '.join(str(e).lower() for e in errors)

        if 'timeout' in error_text:
            fixes.append('增加超时时间或实现重试机制')
        if 'connection' in error_text:
            fixes.append('检查网络连接和服务端状态')
        if 'validation' in error_text:
            fixes.append('添加输入验证和数据清洗')
        if 'permission' in error_text:
            fixes.append('检查权限配置和访问控制')
        if 'resource' in error_text:
            fixes.append('优化资源使用或增加资源配置')

        return fixes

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

    def _get_recommended_practices(self, skill_name: str) -> List[Dict[str, Any]]:
        """获取推荐实践"""
        practices = self.best_practices.get(skill_name, [])
        sorted_practices = sorted(practices,
                                  key=lambda x: x['performance_score'],
                                  reverse=True)
        return sorted_practices[:3]

    def _get_common_pitfalls(self, skill_name: str) -> List[str]:
        """获取常见陷阱"""
        failures = self.failure_cases.get(skill_name, [])
        pitfalls = set()

        for failure in failures:
            analysis = failure.get('error_analysis', {})
            patterns = analysis.get('common_patterns', [])
            pitfalls.update(patterns)

        return list(pitfalls)[:5]

    def search_similar_experiences(self, query_context: Dict[str, Any],
                                   skill_name: str, top_k: int = 5) -> List[Experience]:
        """搜索相似经验"""
        similar_experiences = []

        for exp in self.experiences:
            if exp.skill_name != skill_name:
                continue

            similarity = self._calculate_similarity(exp.context, query_context)
            similar_experiences.append((exp, similarity))

        similar_experiences.sort(key=lambda x: x[1], reverse=True)

        return [exp for exp, _ in similar_experiences[:top_k]]

    def _calculate_similarity(self, context1: Dict[str, Any],
                             context2: Dict[str, Any]) -> float:
        """计算上下文相似度"""
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0

        matches = sum(1 for key in common_keys
                      if context1[key] == context2[key])

        return matches / len(common_keys)

    def save_to_disk(self):
        """保存到磁盘"""
        if not self.storage_path.exists():
            self.storage_path.mkdir(parents=True, exist_ok=True)

        with open(self.storage_path / "experiences.json", 'w', encoding='utf-8') as f:
            json.dump([exp.to_dict() for exp in self.experiences], f, indent=2, default=str)

        with open(self.storage_path / "best_practices.json", 'w', encoding='utf-8') as f:
            json.dump(self.best_practices, f, indent=2, default=str)

        with open(self.storage_path / "failure_cases.json", 'w', encoding='utf-8') as f:
            json.dump(self.failure_cases, f, indent=2, default=str)

        with open(self.storage_path / "skill_templates.json", 'w', encoding='utf-8') as f:
            json.dump(self.skill_templates, f, indent=2, default=str)

    def load_from_disk(self):
        """从磁盘加载"""
        try:
            with open(self.storage_path / "experiences.json", 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
                self.experiences = [Experience(
                    skill_name=e['skill_name'],
                    context=e['context'],
                    outcome=e['outcome'],
                    timestamp=datetime.fromisoformat(e['timestamp'])
                ) for e in exp_data]

            with open(self.storage_path / "best_practices.json", 'r', encoding='utf-8') as f:
                self.best_practices = json.load(f)

            with open(self.storage_path / "failure_cases.json", 'r', encoding='utf-8') as f:
                self.failure_cases = json.load(f)

            with open(self.storage_path / "skill_templates.json", 'r', encoding='utf-8') as f:
                self.skill_templates = json.load(f)

        except FileNotFoundError:
            print("No existing knowledge base found, starting fresh")
        except json.JSONDecodeError as e:
            print(f"Error loading knowledge base: {e}")

    def _load_from_disk(self):
        """从磁盘加载数据（内部方法，兼容旧版本）"""
        self.load_from_disk()

    def get_best_practices_for_skill(self, skill_name: str) -> List[Dict[str, Any]]:
        """获取指定技能的最佳实践"""
        practices = self.best_practices.get(skill_name, [])
        return sorted(practices, key=lambda x: x.get('performance_score', 0), reverse=True)

    def get_failure_analysis_for_skill(self, skill_name: str) -> List[Dict[str, Any]]:
        """获取指定技能的失败案例分析"""
        return self.failure_cases.get(skill_name, [])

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
        if metadata:
            outcome_with_result['metadata'] = metadata

        experience = Experience(
            skill_name=skill_name,
            context=context,
            outcome=outcome_with_result
        )
        self.knowledge_repo.add_experience(experience)

    def record_failure(self, skill_name: str, context: Dict[str, Any],
                      errors: List[str], metadata: Dict[str, Any] = None):
        """记录失败经验"""
        outcome_with_result = {
            'success': False,
            'performance_score': 0.0,
            'errors': errors
        }
        if metadata:
            outcome_with_result['metadata'] = metadata

        experience = Experience(
            skill_name=skill_name,
            context=context,
            outcome=outcome_with_result
        )
        self.knowledge_repo.add_experience(experience)

    def get_recommendations(self, skill_name: str, current_context: Dict[str, Any]) -> Dict[str, Any]:
        """获取推荐建议"""
        similar_experiences = self.knowledge_repo.search_similar_experiences(
            current_context, skill_name, top_k=3
        )

        best_practices = self.knowledge_repo.get_best_practices_for_skill(skill_name)
        failure_analysis = self.knowledge_repo.get_failure_analysis_for_skill(skill_name)

        return {
            'similar_experiences': [exp.to_dict() for exp in similar_experiences],
            'recommended_practices': best_practices[:3] if best_practices else [],
            'common_pitfalls': self.knowledge_repo._get_common_pitfalls(skill_name),
            'failure_patterns': [f.get('error_analysis', {}) for f in failure_analysis[:3]]
        }


# 创建全局知识库实例
knowledge_base = KnowledgeBase()

# 创建全局知识仓库实例
knowledge_repository = KnowledgeRepository()
