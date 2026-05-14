from typing import Dict, Any, List
from core.evolution_engine import SelfEvolutionEngine
from core.knowledge_graph import KnowledgeGraph
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="Evolution Engine API", version="1.0")

kg = KnowledgeGraph()
evolution_engine = SelfEvolutionEngine(kg)

class Experience(BaseModel):
    skill: str
    context: Dict[str, Any]
    outcome: Dict[str, Any]

class EvolutionResponse(BaseModel):
    status: str
    reason: str = None
    new_patterns: List[Dict[str, Any]] = None
    total_experiences: int = 0

@app.post("/api/v1/evolve/experience", response_model=EvolutionResponse)
def submit_experience(experience: Experience):
    result = evolution_engine.evolve({
        'skill': experience.skill,
        'context': experience.context,
        'outcome': experience.outcome,
        'timestamp': datetime.now()
    })

    if result['status'] == 'rejected':
        raise HTTPException(status_code=400, detail=result.get('reason', 'Invalid experience'))

    return EvolutionResponse(
        status=result['status'],
        new_patterns=result.get('new_patterns', {}).get('patterns', []),
        total_experiences=result.get('total_experiences', 0)
    )

@app.get("/api/v1/evolve/status", response_model=Dict[str, Any])
def get_status():
    stats = evolution_engine.get_evolution_stats()
    return {
        "status": "running",
        "stats": stats,
        "last_updated": datetime.now().isoformat()
    }

@app.get("/api/v1/evolve/patterns", response_model=Dict[str, Any])
def get_patterns(limit: int = 10):
    patterns = evolution_engine.patterns[-limit:]
    return {
        "count": len(patterns),
        "patterns": patterns
    }

@app.get("/api/v1/evolve/stats", response_model=Dict[str, Any])
def get_stats():
    return evolution_engine.get_evolution_stats()

@app.post("/api/v1/evolve/reset")
def reset_evolution():
    evolution_engine.reset()
    return {"status": "success", "message": "Evolution engine reset"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
