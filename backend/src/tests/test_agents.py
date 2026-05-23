from __future__ import annotations

import json

import pytest


class _DummyResult:
    def __init__(self, raw: str) -> None:
        self.raw = raw


class _DummyCrew:
    raw_payload = "{}"

    def __init__(self, *args, **kwargs) -> None:
        self.args = args
        self.kwargs = kwargs

    def kickoff(self) -> _DummyResult:
        return _DummyResult(self.raw_payload)


CASES = [
    (
        "run_safety_check",
        ("severe headache",),
        {
            "is_emergency": False,
            "emergency_type": None,
            "recommended_action": "Proceed to standard triage",
            "reasoning": "No critical red flags present",
        },
        "is_emergency",
    ),
    (
        "run_nurse_triage",
        ("knee pain",),
        {
            "red_flags": False,
            "needs_more_info": True,
            "questions_for_patient": ["How long have you had the pain?"],
        },
        "needs_more_info",
    ),
    (
        "run_doctor_diagnosis",
        ({"pain_location": "knee", "duration": "3 days"},),
        {
            "hypotheses": [
                {
                    "condition": "Knee sprain",
                    "confidence_score": 42,
                    "reasoning": "Pain after activity",
                }
            ],
            "recommended_questions": ["Any swelling or instability?"],
            "recommended_tests": [],
            "disclaimer": "This is not a medical diagnosis.",
        },
        "hypotheses",
    ),
    (
        "run_rag_validation",
        ({"hypotheses": []},),
        {
            "guideline_references": ["NICE"],
            "diagnosis_supported": True,
            "evidence_based_adjustments": None,
        },
        "diagnosis_supported",
    ),
    (
        "run_medication_safety",
        ({"pain_level": 4}, {"hypotheses": []}),
        {
            "safe_otc_recommendations": ["Paracetamol"],
            "contraindications_flagged": False,
            "allergy_warnings": "Check for allergies",
            "patient_friendly_response": "Rest and monitor symptoms.",
        },
        "patient_friendly_response",
    ),
]


@pytest.mark.parametrize("func_name,args,payload,expected_key", CASES)
def test_agent_runner_parses_json(monkeypatch, func_name, args, payload, expected_key):
    from app.agents import crew as crew_module

    monkeypatch.setattr(crew_module, "Crew", _DummyCrew)
    _DummyCrew.raw_payload = json.dumps(payload)

    runner = getattr(crew_module, func_name)
    result = runner(*args)

    assert expected_key in result
    assert result[expected_key] == payload[expected_key]
