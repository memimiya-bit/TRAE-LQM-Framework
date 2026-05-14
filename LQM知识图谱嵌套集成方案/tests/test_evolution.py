import unittest
from core.knowledge_graph import KnowledgeGraph
from core.evolution_engine import SelfEvolutionEngine

class TestEvolutionEngine(unittest.TestCase):
    def setUp(self):
        self.kg = KnowledgeGraph()
        self.engine = SelfEvolutionEngine(self.kg)

    def test_evolve_with_valid_experience(self):
        experience = {
            "skill": "test_skill",
            "context": {"param1": "value1"},
            "outcome": {"success": True, "performance_score": 0.9}
        }

        result = self.engine.evolve(experience)
        self.assertEqual(result["status"], "evolved")
        self.assertEqual(result["total_experiences"], 1)

    def test_evolve_with_invalid_experience(self):
        experience = {
            "skill": "test_skill"
        }

        result = self.engine.evolve(experience)
        self.assertEqual(result["status"], "rejected")
        self.assertIn("reason", result)

    def test_evolve_multiple_experiences(self):
        experiences = [
            {"skill": "skill1", "context": {}, "outcome": {"success": True, "performance_score": 0.9}},
            {"skill": "skill1", "context": {}, "outcome": {"success": True, "performance_score": 0.85}},
            {"skill": "skill2", "context": {}, "outcome": {"success": True, "performance_score": 0.95}}
        ]

        for exp in experiences:
            self.engine.evolve(exp)

        self.assertEqual(len(self.engine.experiences), 3)

    def test_get_evolution_stats(self):
        for i in range(5):
            experience = {
                "skill": f"skill_{i}",
                "context": {"test": i},
                "outcome": {"success": i < 4, "performance_score": 0.8 + i * 0.02}
            }
            self.engine.evolve(experience)

        stats = self.engine.get_evolution_stats()
        self.assertEqual(stats["total_experiences"], 5)
        self.assertEqual(stats["success_rate"], 4/5)

    def test_pattern_discovery(self):
        for i in range(5):
            experience = {
                "skill": "same_skill",
                "context": {"data_size": "large"},
                "outcome": {"success": True, "performance_score": 0.9}
            }
            self.engine.evolve(experience)

        stats = self.engine.get_evolution_stats()
        self.assertGreater(stats["patterns_discovered"], 0)

    def test_reset(self):
        for i in range(3):
            experience = {
                "skill": f"skill_{i}",
                "context": {},
                "outcome": {"success": True, "performance_score": 0.9}
            }
            self.engine.evolve(experience)

        self.engine.reset()
        self.assertEqual(len(self.engine.experiences), 0)
        self.assertEqual(len(self.engine.patterns), 0)

    def test_confidence_calculation(self):
        experience = {
            "skill": "test",
            "context": {},
            "outcome": {"success": True, "performance_score": 0.8}
        }

        self.engine.evolve(experience)
        refined_exp = self.engine.experiences[0]
        self.assertGreater(refined_exp["confidence"], 0.7)

    def test_integration_with_knowledge_graph(self):
        experience = {
            "skill": "test_skill",
            "context": {"related_service": "orders"},
            "outcome": {"success": True, "performance_score": 0.9}
        }

        self.engine.evolve(experience)
        stats = self.kg.get_statistics()
        self.assertGreater(stats["total_entities"], 0)

if __name__ == '__main__':
    unittest.main()
