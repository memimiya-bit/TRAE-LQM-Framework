from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from core.diagnosis_engine import AutoDiagnoser

def create_diagnosis_example():
    kg = KnowledgeGraph()

    latency_anomaly = KnowledgeEntity(
        entity_type=EntityType.ANOMALY,
        name="high_latency",
        properties={"description": "响应延迟超过200ms", "severity": "high"}
    )
    kg.add_entity(latency_anomaly)

    error_anomaly = KnowledgeEntity(
        entity_type=EntityType.ANOMALY,
        name="error_spike",
        properties={"description": "错误率超过5%", "severity": "critical"}
    )
    kg.add_entity(error_anomaly)

    db_timeout = KnowledgeEntity(
        entity_type=EntityType.ROOT_CAUSE,
        name="database_timeout",
        properties={"description": "数据库连接超时"}
    )
    kg.add_entity(db_timeout)

    resource_bottleneck = KnowledgeEntity(
        entity_type=EntityType.ROOT_CAUSE,
        name="resource_bottleneck",
        properties={"description": "系统资源不足"}
    )
    kg.add_entity(resource_bottleneck)

    optimize_db = KnowledgeEntity(
        entity_type=EntityType.OPTIMIZATION,
        name="optimize_database",
        properties={"description": "优化数据库查询", "action": "add_index"}
    )
    kg.add_entity(optimize_db)

    scale_resources = KnowledgeEntity(
        entity_type=EntityType.OPTIMIZATION,
        name="scale_resources",
        properties={"description": "扩容系统资源", "action": "auto_scaling"}
    )
    kg.add_entity(scale_resources)

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.CAUSES,
        source_entity_id=latency_anomaly.entity_id,
        target_entity_id=db_timeout.entity_id
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.CAUSES,
        source_entity_id=error_anomaly.entity_id,
        target_entity_id=resource_bottleneck.entity_id
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.SOLVED_BY,
        source_entity_id=db_timeout.entity_id,
        target_entity_id=optimize_db.entity_id
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.SOLVED_BY,
        source_entity_id=resource_bottleneck.entity_id,
        target_entity_id=scale_resources.entity_id
    ))

    diagnoser = AutoDiagnoser(kg)

    print("🔍 测试诊断功能...")
    
    result = diagnoser.diagnose("high_latency")
    print(f"\n问题: {result['problem']}")
    print(f"根因路径: {' → '.join(result['root_cause_path'])}")
    print(f"根本原因: {result['root_cause']}")
    print(f"解决方案: {result['solutions']}")
    print(f"置信度: {result['confidence']:.2f}")

    result2 = diagnoser.diagnose("error_spike")
    print(f"\n问题: {result2['problem']}")
    print(f"根因路径: {' → '.join(result2['root_cause_path'])}")
    print(f"根本原因: {result2['root_cause']}")
    print(f"解决方案: {result2['solutions']}")
    print(f"置信度: {result2['confidence']:.2f}")

    print("\n✅ 诊断示例完成")

    return diagnoser

if __name__ == "__main__":
    create_diagnosis_example()
