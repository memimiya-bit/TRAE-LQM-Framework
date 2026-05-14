from typing import Dict, List, Any, Optional
from datetime import datetime
from .knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType


class PatternExtractor:
    """模式提取器"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
    
    def extract_patterns_from_history(self, entity_type: EntityType, limit: int = 10) -> List[Dict[str, Any]]:
        """从历史数据中提取模式"""
        entities = self.knowledge_graph.get_entities_by_type(entity_type)
        
        patterns = []
        entity_groups = {}
        
        for entity in entities:
            key = entity.properties.get('type', 'unknown')
            if key not in entity_groups:
                entity_groups[key] = []
            entity_groups[key].append(entity)
        
        for key, group in entity_groups.items():
            if len(group) >= 3:
                patterns.append({
                    'pattern_type': key,
                    'occurrences': len(group),
                    'confidence': min(1.0, len(group) / 10),
                    'sample_entities': [e.entity_id for e in group[:3]]
                })
        
        patterns.sort(key=lambda x: x['occurrences'], reverse=True)
        
        return patterns[:limit]


class LearningEvolutionGraph:
    """学习进化图谱"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.knowledge_graph = knowledge_graph
        self.pattern_extractor = PatternExtractor(knowledge_graph)
    
    def record_learning_experience(self, experience_data: Dict[str, Any]) -> KnowledgeEntity:
        """记录学习经验"""
        experience_entity = KnowledgeEntity(
            entity_type=EntityType.LEARNING_PATTERN,
            name=f"pattern_{experience_data.get('type', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            properties={
                'type': experience_data.get('type'),
                'category': experience_data.get('category', 'general'),
                'description': experience_data.get('description'),
                'source': experience_data.get('source', 'system'),
                'timestamp': datetime.now().isoformat(),
                'metrics': experience_data.get('metrics', {}),
                'success_rate': experience_data.get('success_rate', 0.0),
                'applicability': experience_data.get('applicability', [])
            },
            confidence=experience_data.get('confidence', 0.7)
        )
        
        self.knowledge_graph.add_entity(experience_entity)
        
        return experience_entity
    
    def discover_patterns(self) -> List[Dict[str, Any]]:
        """发现新模式"""
        patterns = []
        
        # 从异常中提取模式
        anomaly_patterns = self.pattern_extractor.extract_patterns_from_history(EntityType.ANOMALY)
        for pattern in anomaly_patterns:
            patterns.append({
                'type': 'anomaly_pattern',
                'pattern_type': pattern['pattern_type'],
                'occurrences': pattern['occurrences'],
                'confidence': pattern['confidence'],
                'category': 'anomaly'
            })
        
        # 从优化建议中提取模式
        optimization_patterns = self.pattern_extractor.extract_patterns_from_history(EntityType.OPTIMIZATION)
        for pattern in optimization_patterns:
            patterns.append({
                'type': 'optimization_pattern',
                'pattern_type': pattern['pattern_type'],
                'occurrences': pattern['occurrences'],
                'confidence': pattern['confidence'],
                'category': 'optimization'
            })
        
        # 学习到的模式加入知识图谱
        for pattern in patterns:
            self._add_pattern_to_knowledge(pattern)
        
        return patterns
    
    def _add_pattern_to_knowledge(self, pattern: Dict[str, Any]):
        """将模式添加到知识图谱"""
        existing_pattern = self.knowledge_graph.get_entity_by_name(pattern['pattern_type'], EntityType.LEARNING_PATTERN)
        
        if existing_pattern:
            existing_pattern.properties['occurrences'] = existing_pattern.properties.get('occurrences', 0) + pattern['occurrences']
            existing_pattern.confidence = min(1.0, existing_pattern.confidence + 0.05)
            existing_pattern.updated_at = datetime.now()
        else:
            pattern_entity = KnowledgeEntity(
                entity_type=EntityType.LEARNING_PATTERN,
                name=pattern['pattern_type'],
                properties={
                    'pattern_type': pattern['type'],
                    'occurrences': pattern['occurrences'],
                    'category': pattern['category'],
                    'description': f"自动发现的{pattern['category']}模式"
                },
                confidence=pattern['confidence']
            )
            self.knowledge_graph.add_entity(pattern_entity)
    
    def recommend_optimizations(self) -> List[Dict[str, Any]]:
        """推荐优化方案"""
        recommendations = []
        
        # 基于学习到的模式生成优化建议
        patterns = self.knowledge_graph.get_entities_by_type(EntityType.LEARNING_PATTERN)
        
        for pattern in patterns:
            if pattern.properties.get('occurrences', 0) >= 5:
                recommendations.append({
                    'pattern_name': pattern.name,
                    'pattern_type': pattern.properties.get('pattern_type'),
                    'occurrences': pattern.properties.get('occurrences'),
                    'suggestion': self._generate_suggestion(pattern),
                    'confidence': pattern.confidence,
                    'priority': self._calculate_priority(pattern)
                })
        
        recommendations.sort(key=lambda x: x['priority'], reverse=True)
        
        return recommendations
    
    def _generate_suggestion(self, pattern: KnowledgeEntity) -> str:
        """生成优化建议"""
        pattern_type = pattern.properties.get('pattern_type', '')
        
        if 'anomaly' in pattern_type.lower():
            return f"检测到异常模式 '{pattern.name}' 频繁出现，建议优化相关服务配置或增加监控告警"
        elif 'optimization' in pattern_type.lower():
            return f"发现优化模式 '{pattern.name}'，建议应用到相关服务以提升性能"
        else:
            return f"发现模式 '{pattern.name}'，建议分析其影响并考虑自动化处理"
    
    def _calculate_priority(self, pattern: KnowledgeEntity) -> float:
        """计算优先级"""
        occurrences = pattern.properties.get('occurrences', 0)
        confidence = pattern.confidence
        
        # 优先级 = 出现次数 * 置信度
        return occurrences * confidence
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """获取学习统计信息"""
        patterns = self.knowledge_graph.get_entities_by_type(EntityType.LEARNING_PATTERN)
        
        stats = {
            'total_patterns': len(patterns),
            'anomaly_patterns': 0,
            'optimization_patterns': 0,
            'avg_confidence': 0.0,
            'total_occurrences': 0
        }
        
        if patterns:
            total_confidence = 0.0
            total_occurrences = 0
            
            for pattern in patterns:
                category = pattern.properties.get('category', '')
                if category == 'anomaly':
                    stats['anomaly_patterns'] += 1
                elif category == 'optimization':
                    stats['optimization_patterns'] += 1
                
                total_confidence += pattern.confidence
                total_occurrences += pattern.properties.get('occurrences', 0)
            
            stats['avg_confidence'] = round(total_confidence / len(patterns), 2)
            stats['total_occurrences'] = total_occurrences
        
        return stats
    
    def solidify_knowledge(self, pattern_name: str):
        """固化知识"""
        pattern = self.knowledge_graph.get_entity_by_name(pattern_name, EntityType.LEARNING_PATTERN)
        
        if pattern:
            pattern.confidence = min(1.0, pattern.confidence + 0.1)
            pattern.properties['solidified'] = True
            pattern.properties['solidified_at'] = datetime.now().isoformat()
            pattern.updated_at = datetime.now()
            
            return {
                'status': 'success',
                'message': f"知识模式 '{pattern_name}' 已固化",
                'new_confidence': pattern.confidence
            }
        else:
            return {
                'status': 'error',
                'message': f"未找到知识模式 '{pattern_name}'"
            }