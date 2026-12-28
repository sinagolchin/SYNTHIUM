"""FastAPI backend for Omega Prime. Every score it returns is UNTESTED.

    python -m pip install -r synthium/legacy/omega_prime/requirements.txt
    python -m uvicorn synthium.legacy.omega_prime.app:app

There is no login: anyone who can reach the server can read any user_id's history, so
keep it on your own machine. History is held in memory and lost on restart.
"""
import json
import logging
import math
from datetime import datetime
from functools import lru_cache
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .engine import SynthiumEngine
from .vectors import EVIDENCE, SynthiumVector

log = logging.getLogger(__name__)

MODEL_NAME = "all-MiniLM-L6-v2"

# Anchor sentences: the two poles of each dimension. The text is compared with both.
ANCHORS = {
    "v_high": "I am rushing, moving fast, frantic, panicked, urgent.",
    "v_low":  "I am stuck, frozen, slow, sluggish, paralyzed.",
    "R_high": "I feel resistance, friction, pain, trauma, blocked, hated.",
    "R_low":  "I feel easy, smooth, accepting, allowing, open.",
    "r_high": "I feel connected, loved, understood, resonant, in tune.",
    "r_low":  "I feel lonely, isolated, misunderstood, disconnected.",
    "S_high": "I am confused, chaotic, messy, foggy, overwhelmed.",
    "S_low":  "I am clear, organized, structured, clean, ordered."
}


@lru_cache(maxsize=1)
def get_model():
    """Load the sentence model on first use (downloads it the first time)."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


@lru_cache(maxsize=1)
def anchor_embeddings():
    model = get_model()
    return {key: model.encode(text) for key, text in ANCHORS.items()}


def _cosine(a, b) -> float:
    dot = sum(float(x) * float(y) for x, y in zip(a, b))
    norm = math.sqrt(sum(float(x) ** 2 for x in a)) * math.sqrt(sum(float(y) ** 2 for y in b))
    return dot / norm if norm else 0.0


def description_to_vector(description: str) -> SynthiumVector:
    """Place a text on the five dimensions by its similarity to the anchor sentences.

    The steepness 5 and the rule for C are hand-set. Nobody has checked these vectors
    against how people rate their own state: UNTESTED.
    """
    anchors = anchor_embeddings()
    text = get_model().encode(description)
    scores = {key: _cosine(text, emb) for key, emb in anchors.items()}

    def dimension(name: str) -> float:
        delta = scores[f"{name}_high"] - scores[f"{name}_low"]
        return 1.0 / (1.0 + math.exp(-5 * delta))

    S = dimension("S")
    # Capacity is not read from the text at all; it is assumed to fall as entropy rises.
    C = max(0.1, min(1.0, 1.0 - S * 0.5))
    return SynthiumVector(v=dimension("v"), R=dimension("R"), r=dimension("r"), C=C, S=S)


class AnalyzeRequest(BaseModel):
    description: str = Field(min_length=1)
    user_id: str = "anonymous"


class TransformRequest(BaseModel):
    current_description: str = Field(min_length=1)
    target_state: str = Field(min_length=1)
    user_id: str = "anonymous"


app = FastAPI(
    title="Synthium Omega Prime API (legacy)",
    description="Places text on five dimensions. Every score is UNTESTED. Not medical advice.",
    version="2.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SynthiumEngine()


def _now() -> str:
    return datetime.now().isoformat()


async def _vector_for(description: str) -> SynthiumVector:
    try:
        return await run_in_threadpool(description_to_vector, description)
    except Exception as e:
        log.exception("text model failed")
        raise HTTPException(status_code=503, detail="The text model is not available") from e


@app.get("/")
async def root():
    return {
        "api": "Synthium Omega Prime (legacy)",
        "version": "2.1.0",
        "evidence": EVIDENCE,
        "endpoints": {
            "/analyze": "POST - Place a description on the five dimensions",
            "/phenomena": "GET - List the catalogue",
            "/phenomena/{id}": "GET - One catalogue entry",
            "/transform": "POST - Compare a description with a target state",
            "/trends": "GET - Change across a user's descriptions",
            "/health": "GET - Server status",
            "/ws": "WebSocket - ping and analyze messages",
        },
    }


@app.post("/analyze")
async def analyze_state(body: AnalyzeRequest):
    vector = await _vector_for(body.description)
    analysis = engine.analyze_state(vector)
    timestamp = _now()
    engine.db.add_user_state(body.user_id, {
        "timestamp": timestamp,
        "description": body.description,
        "vector": vector.to_dict(),
        "analysis": analysis,
    })
    return {
        "user_id": body.user_id,
        "input": body.description,
        "analysis": analysis,
        "timestamp": timestamp,
    }


@app.get("/phenomena")
async def list_phenomena(
    phase: Optional[str] = Query(None, description="Filter by catalogue phase"),
    tag: Optional[str] = Query(None, description="Filter by tag"),
    limit: Optional[int] = Query(None, ge=1),
):
    found = [
        p for p in engine.db.get_all_phenomena()
        if (phase is None or p.phase == phase) and (tag is None or tag in p.tags)
    ]
    found = found[:limit]
    return {"evidence": EVIDENCE, "total": len(found), "phenomena": [p.to_dict() for p in found]}


@app.get("/phenomena/{phenomenon_id}")
async def get_phenomenon(phenomenon_id: int):
    phenomenon = engine.db.get_phenomenon(phenomenon_id)
    if not phenomenon:
        raise HTTPException(status_code=404, detail=f"Phenomenon {phenomenon_id} not found")
    related = [engine.db.get_phenomenon(i) for i in phenomenon.related_to]
    result = phenomenon.to_dict()
    result["evidence"] = EVIDENCE
    result["related_phenomena"] = [
        {"id": p.id, "term": p.term, "description": p.description} for p in related if p
    ]
    return result


@app.post("/transform")
async def create_transformation(body: TransformRequest):
    current = await _vector_for(body.current_description)
    plan = engine.create_transformation_plan(current, body.target_state)
    if "error" in plan:
        raise HTTPException(status_code=400, detail=plan["error"])
    return {
        "user_id": body.user_id,
        "current_description": body.current_description,
        "target_state": body.target_state,
        "plan": plan,
        "timestamp": _now(),
    }


@app.get("/trends")
async def analyze_trends(user_id: str = Query(...), limit: int = Query(10, ge=2)):
    """Last minus first over the user's most recent states. Two points are not a trend test."""
    trajectory = engine.db.get_user_trajectory(user_id)
    if not trajectory:
        raise HTTPException(status_code=404, detail=f"No history found for user {user_id}")
    total = len(trajectory)
    trajectory = trajectory[-limit:]
    if len(trajectory) < 2:
        return {
            "user_id": user_id,
            "message": "Need at least 2 data points for trend analysis",
            "total_states": total,
        }

    first, last = trajectory[0], trajectory[-1]
    change = {k: getattr(last, k) - getattr(first, k) for k in ("v", "R", "r", "C", "S")}
    wellbeing_now = engine.calculate_wellbeing(last)
    wellbeing_change = wellbeing_now - engine.calculate_wellbeing(first)

    insights = []
    if abs(wellbeing_change) > 0.1:
        insights.append(f"Wellbeing score went {'up' if wellbeing_change > 0 else 'down'}")
    if abs(change["S"]) > 0.2:
        insights.append(f"Entropy score went {'up' if change['S'] > 0 else 'down'}")
    if abs(change["r"]) > 0.2:
        insights.append(f"Resonance score went {'up' if change['r'] > 0 else 'down'}")

    return {
        "evidence": EVIDENCE,
        "user_id": user_id,
        "total_states": total,
        "analyzed_states": len(trajectory),
        "current_wellbeing": round(wellbeing_now, 3),
        "wellbeing_trend": round(wellbeing_change, 3),
        "dimension_trends": {k: round(x, 3) for k, x in change.items()},
        "insights": insights,
        "trajectory": [v.to_dict() for v in trajectory[-5:]],
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Answers each client's own messages. Results are never sent to other clients."""
    await websocket.accept()
    try:
        await websocket.send_json({"type": "connection", "evidence": EVIDENCE, "timestamp": _now()})
        while True:
            try:
                data = json.loads(await websocket.receive_text())
            except ValueError:
                data = None
            kind = data.get("type") if isinstance(data, dict) else None
            if kind == "ping":
                await websocket.send_json({"type": "pong", "timestamp": _now()})
            elif kind == "analyze" and isinstance(data.get("description"), str) and data["description"]:
                try:
                    vector = await _vector_for(data["description"])
                except HTTPException as e:
                    await websocket.send_json({"type": "error", "message": e.detail})
                    continue
                await websocket.send_json({
                    "type": "analysis_result",
                    "user_id": data.get("user_id", "anonymous"),
                    "analysis": engine.analyze_state(vector),
                    "timestamp": _now(),
                })
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": "Send {\"type\": \"ping\"} or {\"type\": \"analyze\", \"description\": \"...\"}",
                })
    except WebSocketDisconnect:
        pass


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": _now(),
        "nlp_model_loaded": get_model.cache_info().currsize > 0,
    }
