from typing import Dict, List, Any, Optional, Set
from datetime import datetime
from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType


class ConfigDependencyAnalyzer:
    """配置依赖分析器"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
    
    def analyze_config_affects(self, config_entity: KnowledgeEntity) -> List[KnowledgeRelation]:
        """分析配置影响的服务"""
        relations = []
        affected_services = config_entity.properties.get('affects_services', [])
        
        for service_name in affected_services:
            service_entity = self.knowledge_graph.get_entity_by_name(service_name, EntityType.SERVICE)
            if service_entity:
                relation = KnowledgeRelation(
                    relation_type=RelationType.AFFECTS,
                    source_entity_id=config_entity.entity_id,
                    target_entity_id=service_entity.entity_id,
                    properties={
                        'affect_type': 'configuration',
                        'discovered_at': datetime.now().isoformat()
                    }
                )
                relations.append(relation)
        
        return relations
    
    def analyze_config_hierarchy(self, config_entity: KnowledgeEntity) -> List[KnowledgeRelation]:
        """分析配置层级关系"""
        relations = []
        parent_config = config_entity.properties.get('parent_config')
        
        if parent_config:
            parent_entity = self.knowledge_graph.get_entity_by_name(parent_config, EntityType.CONFIG)
            if parent_entity:
                relation = KnowledgeRelation(
                    relation_type=RelationType.BELONGS_TO,
                    source_entity_id=config_entity.entity_id,
                    target_entity_id=parent_entity.entity_id,
                    properties={
                        'hierarchy_type': 'config_parent',
                        'discovered_at': datetime.now().isoformat()
                    }
                )
                relations.append(relation)
        
        return relations


class ConfigurationKnowledgeGraph:
    """配置知识图谱"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.config_analyzer = ConfigDependencyAnalyzer(knowledge_graph)
    
    def build_config_graph(self, config_entities: List[KnowledgeEntity]):
        """构建配置知识图谱"""
        for config in config_entities:
            affect_relations = self.config_analyzer.analyze_config_affects(config)
            for relation in affect_relations:
                self.knowledge_graph.add_relation(relation)
            
            hierarchy_relations = self.config_analyzer.analyze_config_hierarchy(config)
            for relation in hierarchy_relations:
                self.knowledge_graph.add_relation(relation)
    
    def find_config_impacted_services(self, config_entity: KnowledgeEntity) -> List[KnowledgeEntity]:
        """查找受配置影响的服务"""
        impacted_services = []
        
        related_entities = self.knowledge_graph.find_related_entities(
            config_entity.entity_id,
            relation_type=RelationType.AFFECTS,
            max_depth=1
        )
        
        for entity, relation in related_entities:
            if entity.entity_type == EntityType.SERVICE:
                impacted_services.append(entity)
        
        return impacted_services
    
    def validate_config_consistency(self) -> Dict[str, Any]:
        """验证配置一致性"""
        configs = self.knowledge_graph.get_entities_by_type(EntityType.CONFIG)
        
        issues = []
        warnings = []
        
        for config in configs:
            # 检查配置值是否在允许范围内
            valid_range = config.properties.get('valid_range')
            current_value = config.properties.get('value')
            
            if valid_range and current_value is not None:
                min_val, max_val = valid_range
                if not (min_val <= current_value <= max_val):
                    issues.append({
                        'config_name': config.name,
                        'issue_type': 'out_of_range',
                        'current_value': current_value,
                        'valid_range': valid_range,
                        'severity': 'critical'
                    })
            
            # 检查配置是否过期
            expires_at = config.properties.get('expires_at')
            if expires_at:
                expire_date = datetime.fromisoformat(expires_at)
                if expire_date < datetime.now():
                    warnings.append({
                        'config_name': config.name,
                        'issue_type': 'expired',
                        'expires_at': expires_at,
                        'severity': 'warning'
                    })
        
        return {
            'total_configs': len(configs),
            'critical_issues': issues,
            'warnings': warnings,
            'overall_status': 'healthy' if not issues else 'critical'
        }
    
    def suggest_config_optimizations(self) -> List[Dict[str, Any]]:
        """建议配置优化"""
        suggestions = []
        
        configs = self.knowledge_graph.get_entities_by_type(EntityType.CONFIG)
        
        for config in configs:
            # 基于历史数据建议优化
            history = config.properties.get('history', [])
            if len(history) > 10:
                avg_value = sum(h['value'] for h in history) / len(history)
                current_value = config.properties.get('value')
                
                if current_value and abs(current_value - avg_value) / avg_value > 0.3:
                    suggestions.append({
                        'config_name': config.name,
                        'suggestion': f"当前值 {current_value} 偏离历史平均值 {avg_value:.2f} 超过30%，建议审查",
                        'current_value': current_value,
                        'historical_average': round(avg_value, 2),
                        'confidence': 0.8
                    })
        
        return suggestions
    
    def find_config_dependencies(self, config_entity: KnowledgeEntity) -> List[KnowledgeEntity]:
        """查找配置依赖链"""
        dependencies = []
        
        # 查找父配置
        parent_relations = []
        for relation_id, relation in self.knowledge_graph.relations.items():
            if (relation.relation_type == RelationType.BELONGS_TO and
                relation.source_entity_id == config_entity.entity_id):
                parent_entity = self.knowledge_graph.get_entity(relation.target_entity_id)
                if parent_entity:
                    dependencies.append(parent_entity)
        
        return dependencies