import unittest
from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from core.diagnosis_engine import AutoDiagnoser, DiagnosisGraph

class TestIntegration(unittest.TestCase):
    def setUp(self):
        self.kg = KnowledgeGraph()

    def test_diagnoser_integration(self):
        anomaly = KnowledgeEntity(
            entity_type=EntityType.ANOMALY,
            name="high_latency"
        )
        cause = KnowledgeEntity(
            entity_type=EntityType.ROOT_CAUSE,
            name="database_timeout"
        )
        solution = KnowledgeEntity(
            entity_type=EntityType.OPTIMIZATION,
            name="optimize_queries"
        )

        self.kg.add_entity(anomaly)
        self.kg.add_entity(cause)
        self.kg.add_entity(solution)

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CAUSES,
            source_entity_id=anomaly.entity_id,
            target_entity_id=cause.entity_id
        ))

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.SOLVED_BY,
            source_entity_id=cause.entity_id,
            target_entity_id=solution.entity_id
        ))

        diagnoser = AutoDiagnoser(self.kg)
        result = diagnoser.diagnose("high_latency")

        self.assertEqual(result["problem"], "high_latency")
        self.assertEqual(result["root_cause"], "database_timeout")
        self.assertIn("optimize_queries", result["solutions"])

    def test_evolution_with_diagnosis(self):
        from core.evolution_engine import SelfEvolutionEngine

        engine = SelfEvolutionEngine(self.kg)

        experience = {
            "skill": "diagnosis",
            "context": {"problem": "high_latency", "solution": "optimize_queries"},
            "outcome": {"success": True, "performance_score": 0.9}
        }

        result = engine.evolve(experience)
        self.assertEqual(result["status"], "evolved")

        patterns = engine.get_evolution_stats()
        self.assertGreaterEqual(patterns["total_experiences"], 1)

    def test_knowledge_graph_export_import(self):
        entity = KnowledgeEntity(
            entity_type=EntityType.SERVICE,
            name="test_service"
        )
        self.kg.add_entity(entity)

        exported = self.kg.export_graph()
        self.assertIsInstance(exported, dict)
        self.assertIn("entities", exported)
        self.assertEqual(len(exported["entities"]), 1)

    def test_diagnosis_graph_add_and_query(self):
        dg = DiagnosisGraph()

        dg.add_diagnosis("slow_response", "network_delay", "increase_bandwidth")
        dg.add_diagnosis("slow_response", "network_delay", "use_cdn")
        dg.add_diagnosis("network_delay", "router_issue", "restart_router")

        root_cause = dg.find_root_cause("slow_response")
        self.assertIn("slow_response", root_cause)
        self.assertIn("network_delay", root_cause)

        solutions = dg.get_solution("network_delay")
        self.assertIsInstance(solutions, list)
        self.assertIn("increase_bandwidth", solutions)

    def test_service_graph_with_dependencies(self):
        api_gateway = KnowledgeEntity(entity_type=EntityType.SERVICE, name="api_gateway")
        users = KnowledgeEntity(entity_type=EntityType.SERVICE, name="users")
        orders = KnowledgeEntity(entity_type=EntityType.SERVICE, name="orders")

        self.kg.add_entity(api_gateway)
        self.kg.add_entity(users)
        self.kg.add_entity(orders)

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=api_gateway.entity_id,
            target_entity_id=users.entity_id
        ))

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=api_gateway.entity_id,
            target_entity_id=orders.entity_id
        ))

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.DEPENDS_ON,
            source_entity_id=orders.entity_id,
            target_entity_id=users.entity_id
        ))

        related = self.kg.find_related_entities(api_gateway.entity_id, max_depth=2)
        self.assertEqual(len(related), 2)

        all_services = self.kg.get_entities_by_type(EntityType.SERVICE)
        self.assertEqual(len(all_services), 3)

    def test_complete_workflow(self):
        from core.evolution_engine import SelfEvolutionEngine
        from core.diagnosis_engine import AutoDiagnoser

        engine = SelfEvolutionEngine(self.kg)
        diagnoser = AutoDiagnoser(self.kg)

        experiences = [
            {"skill": "diagnosis", "context": {"problem": "latency"}, "outcome": {"success": True, "performance_score": 0.9}},
            {"skill": "optimization", "context": {"target": "database"}, "outcome": {"success": True, "performance_score": 0.85}}
        ]

        for exp in experiences:
            engine.evolve(exp)

        stats = engine.get_evolution_stats()
        self.assertEqual(stats["total_experiences"], 2)

if __name__ == '__main__':
    unittest.main()
