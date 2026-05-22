from __future__ import annotations


def test_openapi_metadata(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data.get("info", {}).get("title") == "Medical Triage AI Assistant"


def test_triage_emergency_flow(client, monkeypatch):
    from app.api import triage as triage_module

    monkeypatch.setattr(triage_module, "run_safety_check", lambda _: {"is_emergency": True})

    response = client.post("/api/v1/triage", json={"report": "severe chest pain"})
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "CRITICAL_EMERGENCY"


def test_triage_needs_more_info_flow(client, monkeypatch):
    from app.api import triage as triage_module

    monkeypatch.setattr(triage_module, "run_safety_check", lambda _: {"is_emergency": False})
    monkeypatch.setattr(triage_module, "run_nurse_triage", lambda _: {"needs_more_info": True, "questions_for_patient": ["q1"]})

    response = client.post("/api/v1/triage", json={"report": "headache"})
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "AWAITING_USER_REPLY"
    assert payload.get("nurse_questions") == ["q1"]


def test_triage_completed_flow(client, monkeypatch):
    from app.api import triage as triage_module

    monkeypatch.setattr(triage_module, "run_safety_check", lambda _: {"is_emergency": False})
    monkeypatch.setattr(triage_module, "run_nurse_triage", lambda _: {"needs_more_info": False})
    monkeypatch.setattr(triage_module, "run_doctor_diagnosis", lambda _: {"diagnosis": "viral"})
    monkeypatch.setattr(triage_module, "run_rag_validation", lambda _: {"ok": True})
    monkeypatch.setattr(
        triage_module,
        "run_medication_safety",
        lambda *_: {"patient_friendly_response": "rest"},
    )

    response = client.post("/api/v1/triage", json={"report": "cough"})
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("status") == "COMPLETED_SAFELY"
    assert payload.get("patient_message") == "rest"
