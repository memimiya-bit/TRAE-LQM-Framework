from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from core.service_graph import ServiceRelationshipGraph


def create_service_graph():
    """创建服务关系图谱示例"""
    kg = KnowledgeGraph()

    api_gateway = KnowledgeEntity(
        entity_type=EntityType.SERVICE,
        name="api_gateway",
        properties={"type": "gateway", "status": "running", "calls": ["users", "orders"]}
    )
    kg.add_entity(api_gateway)

    users_service = KnowledgeEntity(
        entity_type=EntityType.SERVICE,
        name="users",
        properties={"type": "business_service", "status": "running", "data_dependencies": ["user_db"]}
    )
    kg.add_entity(users_service)

    orders_service = KnowledgeEntity(
        entity_type=EntityType.SERVICE,
        name="orders",
        properties={"type": "business_service", "status": "running", "data_dependencies": ["users", "products"]}
    )
    kg.add_entity(orders_service)

    products_service = KnowledgeEntity(
        entity_type=EntityType.SERVICE,
        name="products",
        properties={"type": "business_service", "status": "running"}
    )
    kg.add_entity(products_service)

    knowledge_service = KnowledgeEntity(
        entity_type=EntityType.SERVICE,
        name="knowledge",
        properties={"type": "infrastructure", "status": "running"}
    )
    kg.add_entity(knowledge_service)

    user_db = KnowledgeEntity(
        entity_type=EntityType.CONFIG,
        name="user_db",
        properties={"type": "database", "connection_string": "mysql://localhost:3306/users"}
    )
    kg.add_entity(user_db)

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.CALLS,
        source_entity_id=api_gateway.entity_id,
        target_entity_id=users_service.entity_id,
        properties={"route": "/api/users"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.CALLS,
        source_entity_id=api_gateway.entity_id,
        target_entity_id=orders_service.entity_id,
        properties={"route": "/api/orders"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.DEPENDS_ON,
        source_entity_id=orders_service.entity_id,
        target_entity_id=users_service.entity_id,
        properties={"dependency_type": "data"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.DEPENDS_ON,
        source_entity_id=orders_service.entity_id,
        target_entity_id=products_service.entity_id,
        properties={"dependency_type": "data"}
    ))

    kg.add_relation(KnowledgeRelation(
        relation_type=RelationType.CONTAINS,
        source_entity_id=knowledge_service.entity_id,
        target_entity_id=api_gateway.entity_id,
        properties={"scope": "full"}
    ))

    print("✅ 服务关系图谱创建完成")
    print(f"📊 图谱统计: {kg.get_statistics()}")

    return kg


def demonstrate_service_graph_operations():
    """演示服务关系图谱操作"""
    kg = create_service_graph()
    
    service_graph = ServiceRelationshipGraph(kg)
    
    print("\n" + "="*60)
    print("📈 服务健康分析")
    print("="*60)
    health_result = service_graph.analyze_service_health()
    print(f"总服务数: {health_result['total_services']}")
    print(f"健康: {health_result['healthy']} | 警告: {health_result['warning']} | 严重: {health_result['critical']}")
    print(f"整体健康分数: {health_result['overall_health_score']}")
    
    print("\n" + "="*60)
    print("🌐 影响范围分析 (以orders服务为例)")
    print("="*60)
    orders_service = kg.get_entity_by_name("orders", EntityType.SERVICE)
    if orders_service:
        impact_scope = service_graph.find_impact_scope(orders_service, max_depth=2)
        print(f"影响服务数量: {impact_scope['impacted_service_count']}")
        print(f"影响服务ID: {impact_scope['impacted_service_ids']}")
        print(f"最大影响深度: {impact_scope['max_impact_depth']}")
    
    print("\n" + "="*60)
    print("🔮 故障传播预测")
    print("="*60)
    failure_service = kg.get_entity_by_name("users", EntityType.SERVICE)
    if failure_service:
        # 模拟服务状态变更
        failure_service.properties['status'] = 'down'
        
        propagation = service_graph.predict_failure_propagation(failure_service)
        print(f"风险评分: {propagation['risk_score']}")
        print(f"受影响服务数: {propagation['affected_services']}")
        print("\n传播路径:")
        for path in propagation['propagation_paths']:
            print(f"  → {path['target_service']} (路径长度: {path['path_length']}, 预计时间: {path['estimated_impact_time']}s)")
        
        print("\n缓解建议:")
        for suggestion in propagation['mitigation_suggestions']:
            print(f"  • {suggestion}")
    
    print("\n" + "="*60)
    print("✅ 演示完成")
    print("="*60)


if __name__ == "__main__":
    demonstrate_service_graph_operations()