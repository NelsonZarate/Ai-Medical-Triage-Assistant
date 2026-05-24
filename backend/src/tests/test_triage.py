from __future__ import annotations


def test_openapi_metadata(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data.get("info", {}).get("title") == "Medical Triage AI Assistant"


def test_triage_emergency_flow(client, monkeypatch):
    response = client.post("/api/v1/triage", json={"report": "severe chest pain"})
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "CRITICAL_EMERGENCY"


def test_triage_needs_more_info_flow(client, monkeypatch):
    from app.api import triage as triage_module

    def _unexpected_call(*_args, **_kwargs):
        raise AssertionError("LLM should not be called during deterministic triage.")

    monkeypatch.setattr(triage_module, "run_safety_check", _unexpected_call)
    monkeypatch.setattr(triage_module, "run_doctor_diagnosis", _unexpected_call)
    monkeypatch.setattr(triage_module, "run_rag_validation", _unexpected_call)
    monkeypatch.setattr(triage_module, "run_medication_safety", _unexpected_call)

    response = client.post("/api/v1/triage", json={"report": "headache"})
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "AWAITING_USER_REPLY"
    assert payload.get("nurse_questions") == ["Where exactly is the pain located?"]


def test_triage_completed_flow(client, monkeypatch):
    from app.api import triage as triage_module

    monkeypatch.setattr(triage_module, "run_safety_check", lambda _: {"is_emergency": False})
    monkeypatch.setattr(triage_module, "run_doctor_diagnosis", lambda _: {"diagnosis": "viral"})
    monkeypatch.setattr(triage_module, "run_rag_validation", lambda _: {"ok": True})
    monkeypatch.setattr(
        triage_module,
        "run_medication_safety",
        lambda *_: {"patient_friendly_response": "rest"},
    )

    response = client.post(
        "/api/v1/triage",
        json={
            "report": "knee pain",
            "triage_facts": {
                "chief_complaint": "knee pain",
                "pain_location": "front of knee",
                "duration": "2 days",
                "pain_level": 4,
                "pain_cause": "unknown",
                "age": 30,
                "sex": "male",
                "secondary_symptoms": ["no swelling"],
            },
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "COMPLETED_SAFELY"
    assert payload.get("patient_message") == "rest"
