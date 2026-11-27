import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app_name"] == "CAT Intelligence"


def test_list_rc_passages():
    response = client.get("/api/v1/learn/varc/passages")
    assert response.status_code == 200
    passages = response.json()
    assert len(passages) >= 1
    p = passages[0]
    assert p["title"] == "The Mechanization of Time & Industrial Discipline"
    assert len(p["paragraphs"]) == 3
    assert len(p["questions"]) >= 2
    # Verify verified answer key is present and marked official
    q1 = p["questions"][0]
    assert q1["active_answer_key"] == "B"
    assert q1["is_answer_official"] is True


def test_list_strategies():
    response = client.get("/api/v1/strategies/")
    assert response.status_code == 200
    strategies = response.json()
    assert len(strategies) >= 3
    titles = [s["title"] for s in strategies]
    assert "Tone & Degree of Certainty Elimination" in titles
    assert "Pronoun & Chronological Anchoring in Para Jumbles" in titles


def test_resumable_guided_learning_session():
    # 1. Fetch passage
    passages = client.get("/api/v1/learn/varc/passages").json()
    passage_id = passages[0]["id"]

    # 2. Start session
    start_res = client.post(f"/api/v1/learn/varc/sessions/{passage_id}/start")
    assert start_res.status_code == 200
    sess_data = start_res.json()
    session_id = sess_data["session_id"]
    assert sess_data["current_step_index"] == 0

    # 3. Advance to Step 1 (Paragraph Function Check)
    step_res = client.post(
        f"/api/v1/learn/varc/sessions/{session_id}/step",
        json={
            "current_step_index": 1,
            "session_state_snapshot": {"active_step": "paragraph_function", "inspected_paragraph": 2},
            "score_increment": 10,
            "step_type": "paragraph_function",
            "user_response": {"selected_function": "Presents empirical evidence of worker resistance"},
            "is_correct": True,
            "time_spent_seconds": 35
        }
    )
    assert step_res.status_code == 200
    assert step_res.json()["current_step_index"] == 1
    assert step_res.json()["score"] == 10

    # 4. Resume session
    resume_res = client.post(f"/api/v1/learn/varc/sessions/{passage_id}/start")
    assert resume_res.status_code == 200
    assert resume_res.json()["resumed"] is True
    assert resume_res.json()["current_step_index"] == 1
    assert resume_res.json()["score"] == 10


def test_ai_explanation_generation():
    passages = client.get("/api/v1/learn/varc/passages").json()
    question_id = passages[0]["questions"][0]["id"]

    exp_res = client.post("/api/v1/ai/generate", json={"question_id": question_id})
    assert exp_res.status_code == 200
    explanation = exp_res.json()
    assert explanation["derived_answer"] == "B"
    assert explanation["is_answer_official"] is True
    assert "recognition_trick" in explanation
    assert "solving_strategy" in explanation
    assert "time_saver" in explanation
    assert "common_traps" in explanation
    assert "strategy_limitations" in explanation
    assert len(explanation["common_traps"]) >= 3
