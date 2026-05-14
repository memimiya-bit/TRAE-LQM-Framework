from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType

def create_config_graph():
    kg = KnowledgeGraph()

    db_pool_size = KnowledgeEntity(
        entity_type=EntityType.CONFIG,
        name="db_pool_size",
        properties={"value": 10, "type": "connection_pool", "min": 5, "max": 100}
    )
    kg.add_entity(db_pool_size)

    cache_ttl = KnowledgeEntity(
        entity_type=EntityType.CONFIG,
        name="cache_ttl",
        properties={"value": 300, "type": "cache", "unit": "seconds"}
    )
    kg.add_entity(cache_ttl)

    retry_times = KnowledgeEntity(
        entity_type=EntityType.CONFIG,
        name="retry_times",
        properties={"value": 3, "type": "retry", "max_retries": 5}
    )
    kg.add_entity(retry_times)

    timeout_config = KnowledgeEntity(
        entity_type=EntityType.CONFIG,
        name="request_timeout",
        properties={"value": 30, "type": "timeout", "unit": "seconds"}
    )
    kg.add_entity(timeout_config)

    throughput = KnowledgeEntity(
        entity_type=EntityType.METRIC,
        name="throughput",
        properties={"current": 1200, "unit": "req/s", "target": 1000}
    )
    kg.add_entity(throughput)

    latency = KnowledgeEntity(
        entity_type=EntityType.METRIC,
        name="latency_p95",
        properties={"current": 150, "unit": "ms", "target": 200}
    )
    kg.add_entity(latency)

    hit_rate = KnowledgeEntity(
        entity_type=EntityType.METRIC,
        name="cache_hit_rate",
        properties={"current": 0.85, "target": 0.9}
    )
    kg.add_entity(hit_rate)

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.AFFECTS,
        source_entity_id=db_pool_size.entity_id,
        target_entity_id=throughput.entity_id,
        properties={"weight": 0.8, "impact": "positive"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.AFFECTS,
        source_entity_id=db_pool_size.entity_id,
        target_entity_id=latency.entity_id,
        properties={"weight": 0.6, "impact": "negative"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.AFFECTS,
        source_entity_id=cache_ttl.entity_id,
        target_entity_id=hit_rate.entity_id,
        properties={"weight": 0.9, "impact": "positive"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.AFFECTS,
        source_entity_id=retry_times.entity_id,
        target_entity_id=latency.entity_id,
        properties={"weight": 0.4, "impact": "negative"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.AFFECTS,
        source_entity_id=timeout_config.entity_id,
        target_entity_id=throughput.entity_id,
        properties={"weight": 0.5, "impact": "negative"}
    ))

    print("✅ 配置知识图谱创建完成")
    print(f"📊 图谱统计: {kg.get_statistics()}")

    configs = kg.get_entities_by_type(EntityType.CONFIG)
    print(f"\n⚙️ 配置项 ({len(configs)}):")
    for config in configs:
        print(f"  - {config.name}: {config.properties.get('value')} (影响: ", end="")
        related = kg.find_related_entities(config.entity_id, RelationType.AFFECTS)
        impacts = [f"{e.name}({r.properties.get('weight', 0)*100:.0f}%)" for e, r in related]
        print(", ".join(impacts) if impacts else "无)")

    return kg

if __name__ == "__main__":
    create_config_graph()
