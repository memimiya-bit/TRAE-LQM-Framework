from typing import Dict, Any, List, Optional
from core.knowledge_graph import KnowledgeGraph, KnowledgeEntity, KnowledgeRelation, EntityType, RelationType
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Knowledge Graph API", version="1.0")

kg = KnowledgeGraph()

class NodeCreate(BaseModel):
    entity_type: str
    name: str
    properties: Optional[Dict[str, Any]] = None
    confidence: float = 1.0

class EdgeCreate(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    confidence: float = 1.0
    strength: float = 1.0

class QueryPattern(BaseModel):
    subject: Optional[str] = None
    predicate: Optional[str] = None
    object: Optional[str] = None

@app.post("/api/v1/kg/nodes", response_model=Dict[str, Any])
def add_node(node: NodeCreate):
    try:
        entity_type = EntityType(node.entity_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {node.entity_type}")

    entity = KnowledgeEntity(
        entity_type=entity_type,
        name=node.name,
        properties=node.properties or {},
        confidence=node.confidence
    )
    kg.add_entity(entity)

    return {
        "status": "success",
        "node_id": entity.entity_id,
        "entity_type": entity.entity_type.value,
        "name": entity.name
    }

@app.get("/api/v1/kg/nodes/{node_id}", response_model=Dict[str, Any])
def get_node(node_id: str):
    entity = kg.get_entity(node_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Node not found")

    return {
        "node_id": entity.entity_id,
        "entity_type": entity.entity_type.value,
        "name": entity.name,
        "properties": entity.properties,
        "confidence": entity.confidence,
        "created_at": entity.created_at.isoformat()
    }

@app.get("/api/v1/kg/nodes", response_model=List[Dict[str, Any]])
def list_nodes(entity_type: Optional[str] = None):
    if entity_type:
        try:
            et = EntityType(entity_type)
            entities = kg.get_entities_by_type(et)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid entity type: {entity_type}")
    else:
        entities = list(kg.entities.values())

    return [
        {
            "node_id": e.entity_id,
            "entity_type": e.entity_type.value,
            "name": e.name,
            "confidence": e.confidence
        } for e in entities
    ]

@app.post("/api/v1/kg/edges", response_model=Dict[str, Any])
def add_edge(edge: EdgeCreate):
    if edge.source_id not in kg.entities:
        raise HTTPException(status_code=404, detail=f"Source node {edge.source_id} not found")
    if edge.target_id not in kg.entities:
        raise HTTPException(status_code=404, detail=f"Target node {edge.target_id} not found")

    try:
        relation_type = RelationType(edge.relation_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid relation type: {edge.relation_type}")

    relation = KnowledgeRelation(
        relation_type=relation_type,
        source_entity_id=edge.source_id,
        target_entity_id=edge.target_id,
        confidence=edge.confidence,
        strength=edge.strength
    )
    kg.add_relation(relation)

    return {
        "status": "success",
        "edge_id": relation.relation_id,
        "relation_type": relation.relation_type.value,
        "source_id": relation.source_entity_id,
        "target_id": relation.target_entity_id
    }

@app.post("/api/v1/kg/query", response_model=List[Dict[str, Any]])
def query_graph(pattern: QueryPattern):
    predicate = None
    if pattern.predicate:
        try:
            predicate = RelationType(pattern.predicate)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid predicate: {pattern.predicate}")

    results = kg.query_pattern(
        subject=pattern.subject,
        predicate=predicate,
        obj=pattern.object
    )

    return [
        {
            "subject": r[0],
            "predicate": r[1],
            "object": r[2]
        } for r in results
    ]

@app.post("/api/v1/kg/reason", response_model=Dict[str, Any])
def reason_relations(node_id: str, max_depth: int = 2):
    if node_id not in kg.entities:
        raise HTTPException(status_code=404, detail="Node not found")

    related = kg.find_related_entities(node_id, max_depth=max_depth)

    results = []
    for entity, relation in related:
        results.append({
            "node_id": entity.entity_id,
            "node_name": entity.name,
            "node_type": entity.entity_type.value,
            "relation_type": relation.relation_type.value,
            "confidence": relation.confidence,
            "strength": relation.strength
        })

    return {
        "node_id": node_id,
        "related_count": len(results),
        "results": results
    }

@app.get("/api/v1/kg/export", response_model=Dict[str, Any])
def export_graph():
    return kg.export_graph()

@app.get("/api/v1/kg/stats", response_model=Dict[str, Any])
def get_stats():
    return kg.get_statistics()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
