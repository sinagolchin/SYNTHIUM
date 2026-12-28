"""Omega Prime (Dec 2025): the code runs and says it is UNTESTED. Passing is not validation."""

import asyncio
import csv
import json
import math

import pytest

from synthium.legacy.omega_prime import (
    CORE_PHENOMENA,
    SynthiumEngine,
    SynthiumValidator,
    SynthiumVector,
)
from synthium.legacy.omega_prime.vectors import PREDEFINED_VECTORS

FLOW = {"v": 0.7, "R": 0.2, "r": 0.8, "C": 0.9, "S": 0.1}


@pytest.fixture
def engine():
    return SynthiumEngine()


def validate(engine, data, pid=1):
    return asyncio.run(SynthiumValidator(engine).validate_phenomenon(pid, data))


# -- core ------------------------------------------------------------------------

def test_vector_clamps_and_round_trips():
    v = SynthiumVector(v=1.5, R=-0.5, r=0.5, C=0.5, S=0.5)
    assert (v.v, v.R) == (1.0, 0.0)
    assert SynthiumVector.from_dict(v.to_dict()) == v


def test_distance_and_similarity():
    a, b = SynthiumVector(0, 0, 0, 0, 0), SynthiumVector(1, 1, 1, 1, 1)
    assert a.distance_to(b) == pytest.approx(math.sqrt(5))
    assert a.similarity_to(a) == 1.0 and a.similarity_to(b) == pytest.approx(0.0)


def test_catalogue(engine):
    ids = {p.id for p in CORE_PHENOMENA}
    assert len(ids) == 20
    assert all(set(p.related_to) <= ids for p in CORE_PHENOMENA)
    assert engine.db.get_phenomenon_by_term("inner peace").id == 5


def test_analysis_and_plan_say_untested(engine):
    analysis = engine.analyze_state(PREDEFINED_VECTORS["flow"])
    assert analysis["evidence"] == "UNTESTED"
    assert analysis["similar_phenomena"][0]["phenomenon"] == "Flow State"
    plan = engine.create_transformation_plan(PREDEFINED_VECTORS["burnout"], "peace")
    assert plan["evidence"] == "UNTESTED" and plan["steps"]
    assert "error" in engine.create_transformation_plan(PREDEFINED_VECTORS["burnout"], "nope")


def test_phase_disagreements_are_reported(engine):
    assert {d["term"] for d in engine.phase_disagreements()} == {
        "Flow State", "Joy", "Love", "Presence", "The Void"}


# -- validator -------------------------------------------------------------------

def test_exact_ratings_meet_criteria(engine):
    wellbeing = engine.calculate_wellbeing(SynthiumVector(**FLOW))
    r = validate(engine, [{"vector": FLOW, "phase": "integration", "wellbeing": wellbeing}])
    assert r["validation_metrics"]["vector_closeness"] == 1.0
    assert r["criteria_met"] is True and r["evidence"] == "UNTESTED"


def test_opposite_ratings_score_zero(engine):
    opposite = {"v": 1, "R": 1, "r": 0, "C": 0, "S": 1}  # of Sakshatakara
    r = validate(engine, [{"vector": opposite, "phase": "dissolution", "wellbeing": 0}], pid=18)
    assert r["validation_metrics"]["vector_closeness"] == 0.0
    assert r["criteria_met"] is False


def test_neutral_ratings_never_meet_criteria(engine):
    neutral = dict.fromkeys(FLOW, 0.5)
    for p in CORE_PHENOMENA:
        r = validate(engine, [{"vector": neutral, "phase": p.phase,
                               "wellbeing": engine.calculate_wellbeing(p.vector)}], pid=p.id)
        assert r["criteria_met"] is False, p.term


def test_unmeasured_is_not_a_pass(engine):
    r = validate(engine, [{"vector": FLOW, "phase": "integration"}])
    assert r["validation_metrics"]["wellbeing_closeness"] is None and r["criteria_met"] is False
    assert validate(engine, [])["criteria_met"] is False
    with pytest.raises(ValueError, match="missing dimensions"):
        validate(engine, [{"vector": {"v": 0.5}}])


def test_study_and_export(engine, tmp_path):
    validator = SynthiumValidator(engine)
    study = asyncio.run(validator.run_validation_study(
        [1, 999], {"P1": [{"phenomenon_id": 1, "vector": FLOW}]}, data_source="invented"))
    assert study["summary"] == {"total_phenomena": 2, "criteria_met": 0, "criteria_not_met": 2}
    out = json.load(open(validator.export_validation_results("json", str(tmp_path / "r.json"))))
    assert out["results"][0]["data_source"] == "invented"
    with open(validator.export_validation_results("csv", str(tmp_path / "r.csv")), newline="") as f:
        assert next(csv.DictReader(f))["evidence"] == "UNTESTED"


def test_example_makes_no_validation_claim(capsys):
    from synthium.legacy.omega_prime.examples import validation_example

    asyncio.run(validation_example.main())
    out = capsys.readouterr().out
    assert "invented" in out and "Nothing has been validated" in out
    assert "grounded" not in out


# -- API, with a stand-in for the sentence model -----------------------------------

class FakeModel:
    """One axis per anchor sentence; any other text sits on the ``v_low`` ("stuck") anchor."""

    def encode(self, text):
        from synthium.legacy.omega_prime.app import ANCHORS

        texts = list(ANCHORS.values())
        hot = texts.index(text if text in texts else ANCHORS["v_low"])
        return [float(i == hot) for i in range(len(texts))]


@pytest.fixture
def api(monkeypatch, engine):
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from synthium.legacy.omega_prime import app as module

    module.anchor_embeddings.cache_clear()
    monkeypatch.setattr(module, "get_model", FakeModel)
    monkeypatch.setattr(module, "engine", engine)
    yield TestClient(module.app)
    module.anchor_embeddings.cache_clear()


def test_api_accepts_json_and_keeps_history(api):
    body = {"description": "I feel stuck", "user_id": "u"}
    r = api.post("/analyze", json=body)
    assert r.status_code == 200
    analysis = r.json()["analysis"]
    assert analysis["evidence"] == "UNTESTED"
    assert analysis["vector"]["v"] < 0.01 and analysis["vector"]["R"] == 0.5
    assert "message" in api.get("/trends", params={"user_id": "u"}).json()
    api.post("/analyze", json=body)
    assert api.get("/trends", params={"user_id": "u"}).json()["wellbeing_trend"] == 0
    assert api.get("/trends", params={"user_id": "nobody"}).status_code == 404
    assert api.post("/analyze", json={"description": ""}).status_code == 422


def test_api_transform_and_catalogue(api):
    body = {"current_description": "burned out", "target_state": "peace"}
    assert api.post("/transform", json=body).json()["plan"]["steps"]
    assert api.post("/transform", json={**body, "target_state": "nope"}).status_code == 400
    assert api.get("/phenomena").json()["total"] == 20
    both = api.get("/phenomena", params={"phase": "dissolution", "tag": "absolute"}).json()
    assert [p["term"] for p in both["phenomena"]] == ["This"]
    assert api.get("/phenomena/1").json()["related_phenomena"]
    assert api.get("/phenomena/99").status_code == 404


def test_api_websocket_answers_only_the_sender(api):
    with api.websocket_connect("/ws") as one, api.websocket_connect("/ws") as two:
        one.receive_json(), two.receive_json()
        one.send_json({"type": "analyze", "description": "private"})
        assert one.receive_json()["type"] == "analysis_result"
        api.post("/analyze", json={"description": "private"})
        two.send_json({"type": "ping"})
        assert two.receive_json()["type"] == "pong"  # nothing of the others' came first
        two.send_text("not json")
        assert two.receive_json()["type"] == "error"


def test_api_reports_a_missing_model(api, monkeypatch):
    from synthium.legacy.omega_prime import app as module

    def broken():
        raise OSError("no model")

    monkeypatch.setattr(module, "get_model", broken)
    assert api.post("/analyze", json={"description": "x"}).status_code == 503
