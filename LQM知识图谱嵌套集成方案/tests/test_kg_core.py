import unittest
from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType

class TestKnowledgeGraphCore(unittest.TestCase):
    def setUp(self):
        self.kg = KnowledgeGraph()

    def test_add_entity(self):
        entity = KnowledgeEntity(
            entity_type=EntityType.SERVICE,
            name="test_service",
            properties={"status": "running"}
        )
        self.kg.add_entity(entity)
        
        self.assertIn(entity.entity_id, self.kg.entities)
        self.assertEqual(self.kg.entities[entity.entity_id].name, "test_service")
        self.assertIn(entity.entity_id, self.kg.entity_indices[EntityType.SERVICE])

    def test_add_relation(self):
        entity1 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service1")
        entity2 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service2")
        self.kg.add_entity(entity1)
        self.kg.add_entity(entity2)

        relation = KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=entity1.entity_id,
            target_entity_id=entity2.entity_id
        )
        self.kg.add_relation(relation)

        self.assertIn(relation.relation_id, self.kg.relations)
        self.assertIn(relation.relation_id, self.kg.relation_indices[RelationType.CALLS])

    def test_add_relation_with_missing_entity(self):
        entity1 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service1")
        self.kg.add_entity(entity1)

        relation = KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=entity1.entity_id,
            target_entity_id="non_existent_id"
        )

        with self.assertRaises(ValueError):
            self.kg.add_relation(relation)

    def test_get_entity(self):
        entity = KnowledgeEntity(entity_type=EntityType.SERVICE, name="test")
        self.kg.add_entity(entity)

        retrieved = self.kg.get_entity(entity.entity_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "test")

    def test_get_entities_by_type(self):
        for i in range(3):
            entity = KnowledgeEntity(
                entity_type=EntityType.SERVICE,
                name=f"service_{i}"
            )
            self.kg.add_entity(entity)

        for i in range(2):
            entity = KnowledgeEntity(
                entity_type=EntityType.CONFIG,
                name=f"config_{i}"
            )
            self.kg.add_entity(entity)

        services = self.kg.get_entities_by_type(EntityType.SERVICE)
        configs = self.kg.get_entities_by_type(EntityType.CONFIG)

        self.assertEqual(len(services), 3)
        self.assertEqual(len(configs), 2)

    def test_find_related_entities(self):
        entity1 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service1")
        entity2 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service2")
        entity3 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service3")
        self.kg.add_entity(entity1)
        self.kg.add_entity(entity2)
        self.kg.add_entity(entity3)

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=entity1.entity_id,
            target_entity_id=entity2.entity_id
        ))

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=entity2.entity_id,
            target_entity_id=entity3.entity_id
        ))

        related = self.kg.find_related_entities(entity1.entity_id, max_depth=2)
        self.assertEqual(len(related), 2)

        related_direct = self.kg.find_related_entities(entity1.entity_id, max_depth=1)
        self.assertEqual(len(related_direct), 1)

    def test_query_pattern(self):
        entity1 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service1")
        entity2 = KnowledgeEntity(entity_type=EntityType.SERVICE, name="service2")
        self.kg.add_entity(entity1)
        self.kg.add_entity(entity2)

        self.kg.add_relation(KnowledgeRelation(
            relation_type=RelationType.CALLS,
            source_entity_id=entity1.entity_id,
            target_entity_id=entity2.entity_id
        ))

        results = self.kg.query_pattern(subject=entity1.entity_id)
        self.assertEqual(len(results), 1)

        results = self.kg.query_pattern(predicate=RelationType.CALLS)
        self.assertEqual(len(results), 1)

        results = self.kg.query_pattern(obj=entity2.entity_id)
        self.assertEqual(len(results), 1)

    def test_update_entity_confidence(self):
        entity = KnowledgeEntity(
            entity_type=EntityType.SERVICE,
            name="test",
            confidence=0.8
        )
        self.kg.add_entity(entity)

        self.kg.update_entity_confidence(entity.entity_id, 0.6)
        self.assertAlmostEqual(self.kg.entities[entity.entity_id].confidence, 0.7)

    def test_get_statistics(self):
        for i in range(5):
            entity = KnowledgeEntity(entity_type=EntityType.SERVICE, name=f"service_{i}")
            self.kg.add_entity(entity)

        stats = self.kg.get_statistics()
        self.assertEqual(stats['total_entities'], 5)
        self.assertEqual(stats['total_relations'], 0)

    def test_export_graph(self):
        entity = KnowledgeEntity(entity_type=EntityType.SERVICE, name="test")
        self.kg.add_entity(entity)

        export = self.kg.export_graph()
        self.assertIn('entities', export)
        self.assertIn('relations', export)
        self.assertEqual(len(export['entities']), 1)

if __name__ == '__main__':
    unittest.main()
