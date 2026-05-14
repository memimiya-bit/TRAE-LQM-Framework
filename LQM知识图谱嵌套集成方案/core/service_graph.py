from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType


class ServiceDependencyAnalyzer:
    """服务依赖分析器"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
    
    def analyze_service_calls(self, service: KnowledgeEntity) -> List[KnowledgeRelation]:
        """分析服务调用关系"""
        relations = []
        # 从服务属性中提取调用的服务列表
        called_services = service.properties.get('calls', [])
        
        for called_service_name in called_services:
            called_service = self.knowledge_graph.get_entity_by_name(called_service_name, EntityType.SERVICE)
            if called_service:
                relation = KnowledgeRelation(
                    relation_type=RelationType.CALLS,
                    source_entity_id=service.entity_id,
                    target_entity_id=called_service.entity_id,
                    properties={
                        'call_type': 'direct',
                        'discovered_at': datetime.now().isoformat()
                    }
                )
                relations.append(relation)
        
        return relations
    
    def analyze_data_dependencies(self, service: KnowledgeEntity) -> List[KnowledgeRelation]:
        """分析数据依赖关系"""
        relations = []
        # 从服务属性中提取数据依赖
        data_deps = service.properties.get('data_dependencies', [])
        
        for dep_name in data_deps:
            dep_entity = self.knowledge_graph.get_entity_by_name(dep_name)
            if dep_entity:
                relation = KnowledgeRelation(
                    relation_type=RelationType.DEPENDS_ON,
                    source_entity_id=service.entity_id,
                    target_entity_id=dep_entity.entity_id,
                    properties={
                        'dependency_type': 'data',
                        'discovered_at': datetime.now().isoformat()
                    }
                )
                relations.append(relation)
        
        return relations
    
    def analyze_config_dependencies(self, service: KnowledgeEntity) -> List[KnowledgeRelation]:
        """分析配置依赖关系"""
        relations = []
        # 从服务属性中提取配置依赖
        config_deps = service.properties.get('config_dependencies', [])
        
        for config_name in config_deps:
            config_entity = self.knowledge_graph.get_entity_by_name(config_name, EntityType.CONFIG)
            if config_entity:
                relation = KnowledgeRelation(
                    relation_type=RelationType.CONFIGURED_BY,
                    source_entity_id=service.entity_id,
                    target_entity_id=config_entity.entity_id,
                    properties={
                        'dependency_type': 'config',
                        'discovered_at': datetime.now().isoformat()
                    }
                )
                relations.append(relation)
        
        return relations


class ServiceRelationshipGraph:
    """服务关系图谱"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.service_dependency_analyzer = ServiceDependencyAnalyzer(knowledge_graph)
    
    def build_service_graph(self, service_entities: List[KnowledgeEntity]):
        """构建服务关系图"""
        for service in service_entities:
            call_relations = self.service_dependency_analyzer.analyze_service_calls(service)
            for relation in call_relations:
                self.knowledge_graph.add_relation(relation)
            
            data_relations = self.service_dependency_analyzer.analyze_data_dependencies(service)
            for relation in data_relations:
                self.knowledge_graph.add_relation(relation)
            
            config_relations = self.service_dependency_analyzer.analyze_config_dependencies(service)
            for relation in config_relations:
                self.knowledge_graph.add_relation(relation)
    
    def find_impact_scope(self, service_entity: KnowledgeEntity, max_depth: int = 3) -> Dict[str, Any]:
        """查找影响范围"""
        impacted_services = set()
        affected_relations = []
        
        queue = [(service_entity, 0)]
        visited = set([service_entity.entity_id])
        
        while queue:
            current_service, depth = queue.pop(0)
            
            if depth > max_depth:
                continue
            
            downstream_relations = self.knowledge_graph.find_related_entities(
                current_service.entity_id,
                relation_type=RelationType.DEPENDS_ON,
                max_depth=1
            )
            
            for downstream_entity, relation in downstream_relations:
                if downstream_entity.entity_type == EntityType.SERVICE:
                    if downstream_entity.entity_id not in visited:
                        visited.add(downstream_entity.entity_id)
                        queue.append((downstream_entity, depth + 1))
                    
                    impacted_services.add(downstream_entity.entity_id)
                    affected_relations.append(relation.relation_id)
            
            upstream_relations = []
            for relation_id, relation in self.knowledge_graph.relations.items():
                if (relation.relation_type == RelationType.DEPENDS_ON and
                    relation.target_entity_id == current_service.entity_id):
                    upstream_entity = self.knowledge_graph.get_entity(relation.source_entity_id)
                    if upstream_entity and upstream_entity.entity_type == EntityType.SERVICE:
                        upstream_relations.append((upstream_entity, relation))
            
            for upstream_entity, relation in upstream_relations:
                if upstream_entity.entity_id not in visited:
                    visited.add(upstream_entity.entity_id)
                    queue.append((upstream_entity, depth + 1))
                
                impacted_services.add(upstream_entity.entity_id)
                affected_relations.append(relation.relation_id)
        
        return {
            'impacted_service_count': len(impacted_services),
            'impacted_service_ids': list(impacted_services),
            'affected_relation_ids': affected_relations,
            'max_impact_depth': max_depth
        }
    
    def predict_failure_propagation(self, failure_entity: KnowledgeEntity) -> Dict[str, Any]:
        """预测故障传播"""
        failure_impact = self.find_impact_scope(failure_entity)
        
        propagation_paths = []
        
        for service_id in failure_impact['impacted_service_ids']:
            service = self.knowledge_graph.get_entity(service_id)
            if service:
                path = self._find_shortest_path(failure_entity.entity_id, service_id)
                if path:
                    propagation_paths.append({
                        'target_service': service.name,
                        'path_length': len(path),
                        'path_entities': path,
                        'estimated_impact_time': self._estimate_propagation_time(path)
                    })
        
        risk_score = min(1.0, len(failure_impact['impacted_service_ids']) / 10)
        
        return {
            'risk_score': risk_score,
            'affected_services': len(failure_impact['impacted_service_ids']),
            'propagation_paths': sorted(propagation_paths, key=lambda x: x['path_length'])[:5],
            'mitigation_suggestions': self._generate_mitigation_suggestions(failure_impact)
        }
    
    def _find_shortest_path(self, source_id: str, target_id: str) -> Optional[List[str]]:
        """查找最短路径"""
        if source_id == target_id:
            return [source_id]
        
        visited = set([source_id])
        queue = [(source_id, [source_id])]
        
        while queue:
            current_id, path = queue.pop(0)
            
            related_entities = self.knowledge_graph.find_related_entities(
                current_id,
                max_depth=1
            )
            
            for entity, relation in related_entities:
                if entity.entity_id == target_id:
                    return path + [target_id]
                
                if entity.entity_id not in visited:
                    visited.add(entity.entity_id)
                    queue.append((entity.entity_id, path + [entity.entity_id]))
        
        return None
    
    def _estimate_propagation_time(self, path: List[str]) -> float:
        """估计传播时间"""
        base_time_per_hop = 0.1
        return len(path) * base_time_per_hop
    
    def _generate_mitigation_suggestions(self, impact_scope: Dict[str, Any]) -> List[str]:
        """生成缓解建议"""
        suggestions = []
        impacted_count = impact_scope['impacted_service_count']
        
        if impacted_count >= 5:
            suggestions.append("⚠️ 高影响范围：建议立即启动故障隔离机制")
            suggestions.append("🔄 考虑将关键服务切换到备用实例")
        elif impacted_count >= 2:
            suggestions.append("⚡ 中等影响：监控受影响服务的健康状态")
            suggestions.append("📋 准备降级方案")
        else:
            suggestions.append("✅ 低影响：持续观察")
        
        suggestions.append("🔍 建议检查服务间的熔断和限流配置")
        suggestions.append("📊 分析依赖链优化可能性")
        
        return suggestions
    
    def analyze_service_health(self) -> Dict[str, Any]:
        """分析服务健康状态"""
        services = self.knowledge_graph.get_entities_by_type(EntityType.SERVICE)
        
        healthy_count = 0
        warning_count = 0
        critical_count = 0
        
        service_details = []
        
        for service in services:
            status = service.properties.get('status', 'unknown')
            health_score = self._calculate_health_score(service)
            
            service_details.append({
                'service_name': service.name,
                'status': status,
                'health_score': health_score,
                'dependencies': self._count_dependencies(service)
            })
            
            if health_score >= 0.8:
                healthy_count += 1
            elif health_score >= 0.5:
                warning_count += 1
            else:
                critical_count += 1
        
        total_services = len(services)
        overall_health = (healthy_count * 1.0 + warning_count * 0.5) / total_services if total_services > 0 else 0.0
        
        return {
            'total_services': total_services,
            'healthy': healthy_count,
            'warning': warning_count,
            'critical': critical_count,
            'overall_health_score': round(overall_health, 2),
            'service_details': service_details
        }
    
    def _calculate_health_score(self, service: KnowledgeEntity) -> float:
        """计算服务健康分数"""
        status = service.properties.get('status', 'unknown')
        
        if status == 'running':
            return 1.0
        elif status == 'degraded':
            return 0.6
        elif status == 'warning':
            return 0.4
        elif status == 'down':
            return 0.0
        else:
            return 0.5
    
    def _count_dependencies(self, service: KnowledgeEntity) -> int:
        """计算服务依赖数量"""
        deps = self.knowledge_graph.find_related_entities(
            service.entity_id,
            relation_type=RelationType.DEPENDS_ON,
            max_depth=1
        )
        return len(deps)