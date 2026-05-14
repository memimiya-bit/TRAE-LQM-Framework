import sqlite3
import os
from typing import Dict, Any, List, Optional
import json

class RelationalStore:
    def __init__(self, db_path: str = "./data/lqm.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS entities (
                    entity_id TEXT PRIMARY KEY,
                    entity_type TEXT NOT NULL,
                    name TEXT NOT NULL,
                    properties TEXT,
                    confidence REAL DEFAULT 1.0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS relations (
                    relation_id TEXT PRIMARY KEY,
                    relation_type TEXT NOT NULL,
                    source_entity_id TEXT NOT NULL,
                    target_entity_id TEXT NOT NULL,
                    confidence REAL DEFAULT 1.0,
                    strength REAL DEFAULT 1.0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (source_entity_id) REFERENCES entities(entity_id),
                    FOREIGN KEY (target_entity_id) REFERENCES entities(entity_id)
                )
            ''')
            conn.commit()

    def save_entity(self, entity: Dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO entities
                (entity_id, entity_type, name, properties, confidence, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                entity['entity_id'],
                entity['entity_type'],
                entity['name'],
                json.dumps(entity.get('properties', {})),
                entity.get('confidence', 1.0),
                entity.get('created_at', ''),
                entity.get('updated_at', '')
            ))
            conn.commit()

    def load_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM entities WHERE entity_id = ?', (entity_id,))
            row = cursor.fetchone()
            if row:
                return {
                    'entity_id': row[0],
                    'entity_type': row[1],
                    'name': row[2],
                    'properties': json.loads(row[3]) if row[3] else {},
                    'confidence': row[4],
                    'created_at': row[5],
                    'updated_at': row[6]
                }
        return None

    def save_relation(self, relation: Dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO relations
                (relation_id, relation_type, source_entity_id, target_entity_id,
                 confidence, strength, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                relation['relation_id'],
                relation['relation_type'],
                relation['source_entity_id'],
                relation['target_entity_id'],
                relation.get('confidence', 1.0),
                relation.get('strength', 1.0),
                relation.get('created_at', ''),
                relation.get('updated_at', '')
            ))
            conn.commit()

    def load_all_entities(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM entities')
            results = []
            for row in cursor.fetchall():
                results.append({
                    'entity_id': row[0],
                    'entity_type': row[1],
                    'name': row[2],
                    'properties': json.loads(row[3]) if row[3] else {},
                    'confidence': row[4],
                    'created_at': row[5],
                    'updated_at': row[6]
                })
            return results

    def load_all_relations(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM relations')
            results = []
            for row in cursor.fetchall():
                results.append({
                    'relation_id': row[0],
                    'relation_type': row[1],
                    'source_entity_id': row[2],
                    'target_entity_id': row[3],
                    'confidence': row[4],
                    'strength': row[5],
                    'created_at': row[6],
                    'updated_at': row[7]
                })
            return results

    def delete_entity(self, entity_id: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM relations WHERE source_entity_id = ? OR target_entity_id = ?',
                         (entity_id, entity_id))
            cursor.execute('DELETE FROM entities WHERE entity_id = ?', (entity_id,))
            conn.commit()

    def get_stats(self) -> Dict[str, int]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM entities')
            entity_count = cursor.fetchone()[0]
            cursor.execute('SELECT COUNT(*) FROM relations')
            relation_count = cursor.fetchone()[0]
            return {'entities': entity_count, 'relations': relation_count}
