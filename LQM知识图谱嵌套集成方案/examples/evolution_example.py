from core.knowledge_graph import KnowledgeGraph
from core.evolution_engine import SelfEvolutionEngine
from datetime import datetime

def create_evolution_example():
    kg = KnowledgeGraph()
    engine = SelfEvolutionEngine(kg)

    experiences = [
        {
            "skill": "etl_pipeline",
            "context": {"data_size": "large", "format": "json", "related_service": "orders"},
            "outcome": {"success": True, "performance_score": 0.95},
            "timestamp": datetime.now()
        },
        {
            "skill": "etl_pipeline",
            "context": {"data_size": "medium", "format": "csv", "related_service": "users"},
            "outcome": {"success": True, "performance_score": 0.88},
            "timestamp": datetime.now()
        },
        {
            "skill": "api_optimization",
            "context": {"endpoint": "/api/orders", "method": "GET", "related_service": "api_gateway"},
            "outcome": {"success": True, "performance_score": 0.92},
            "timestamp": datetime.now()
        },
        {
            "skill": "etl_pipeline",
            "context": {"data_size": "small", "format": "json", "related_service": "products"},
            "outcome": {"success": True, "performance_score": 0.98},
            "timestamp": datetime.now()
        },
        {
            "skill": "api_optimization",
            "context": {"endpoint": "/api/users", "method": "POST", "related_service": "api_gateway"},
            "outcome": {"success": False, "performance_score": 0.65},
            "timestamp": datetime.now()
        }
    ]

    print("🚀 执行进化循环...")
    
    for i, exp in enumerate(experiences, 1):
        print(f"\n📊 经验 #{i}: {exp['skill']}")
        result = engine.evolve(exp)
        print(f"   状态: {result['status']}")
        
        if result.get('new_patterns'):
            patterns = result['new_patterns'].get('patterns', [])
            print(f"   发现新模式: {len(patterns)}")
            for pattern in patterns[:2]:
                print(f"     - {pattern.get('skill')} (置信度: {pattern.get('confidence', 0):.2f})")

    stats = engine.get_evolution_stats()
    print("\n📈 进化统计:")
    print(f"   总经验数: {stats['total_experiences']}")
    print(f"   发现模式数: {stats['patterns_discovered']}")
    print(f"   成功率: {stats['success_rate']:.2f}")

    print("\n✅ 进化示例完成")

    return engine

if __name__ == "__main__":
    create_evolution_example()
