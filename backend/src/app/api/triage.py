from fastapi import HTTPException, APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
import re
import json
from app.agents.crew import (
    run_safety_check, 
    run_doctor_diagnosis,
    run_rag_validation,
    run_medication_safety
)
from app.database.database_engine import get_db
from sqlalchemy.orm import Session

router = APIRouter()


def _normalize_question(text: str) -> str:
    return " ".join(text.lower().split())


def _compact_text(text: str, max_chars: int) -> str:
    if not text:
        return ""
    compact = " ".join(text.split())
    if max_chars and len(compact) > max_chars:
        return f"{compact[: max_chars - 3]}..."
    return compact


def _compact_history(
    history: str,
    max_lines: int = 4,
    max_chars: int = 320,
    max_line_chars: int = 160,
) -> str:
    if not history:
        return ""
    lines = [line.strip() for line in history.splitlines() if line.strip()]
    if max_lines:
        lines = lines[-max_lines:]
    lines = [_compact_text(line, max_line_chars) for line in lines]
    compact = "\n".join([line for line in lines if line])
    if max_chars and len(compact) > max_chars:
        compact = compact[: max_chars - 3] + "..."
    return compact


def _compact_triage_facts(triage_facts: Optional[dict], max_chars: int = 600) -> str:
    if not triage_facts or not isinstance(triage_facts, dict):
        return ""

    allowed_keys = (
        "chief_complaint",
        "pain_location",
        "duration",
        "pain_level",
        "pain_level_text",
        "pain_cause",
        "age",
        "sex",
        "demographics_text",
        "secondary_symptoms",
    )
    compact: dict = {}
    for key in allowed_keys:
        value = triage_facts.get(key)
        if value in (None, "", [], {}):
            continue
        if isinstance(value, str):
            compact[key] = _compact_text(value, 120)
        elif isinstance(value, list):
            cleaned = []
            for item in value:
                if item is None:
                    continue
                item_text = _compact_text(str(item), 120)
                if item_text:
                    cleaned.append(item_text)
            if cleaned:
                compact[key] = cleaned[:5]
        else:
            compact[key] = value

    if not compact:
        return ""
    try:
        payload = json.dumps(compact, ensure_ascii=False)
    except (TypeError, ValueError):
        payload = str(compact)
    if max_chars and len(payload) > max_chars:
        payload = payload[: max_chars - 3] + "..."
    return payload


def _next_missing_question(facts: dict) -> Optional[str]:
    if facts.get("chief_complaint") in (None, "", [], {}):
        return "What is your main symptom or complaint?"
    if facts.get("pain_location") in (None, "", [], {}):
        return "Where exactly is the pain located?"
    if facts.get("duration") in (None, "", [], {}):
        return "How long have you been experiencing the pain?"
    if facts.get("pain_level") in (None, "", [], {}) and facts.get("pain_level_text") in (None, "", [], {}):
        return "What is your pain level on a scale of 1 to 10?"
    if facts.get("pain_cause") in (None, "", [], {}):
        return "What triggered the pain (injury, activity, or it started on its own)?"
    if facts.get("age") in (None, "", [], {}) or facts.get("sex") in (None, "", [], {}):
        return "What is your age and sex?"
    if facts.get("secondary_symptoms") in (None, "", [], {}):
        return "Are you experiencing swelling, bruising, or difficulty bearing weight?"
    return None


def _build_facts_state(report: str, triage_facts: Optional[dict]) -> dict:
    facts = dict(triage_facts or {}) if isinstance(triage_facts, dict) else {}
    if report and facts.get("chief_complaint") in (None, "", [], {}):
        facts["chief_complaint"] = report
    return facts


def _extract_pain_level(text: str) -> Optional[int]:
    match = re.search(r"\b(10|[1-9])\b", text)
    return int(match.group(1)) if match else None


def _extract_age_sex(text: str) -> tuple[Optional[int], Optional[str]]:
    age_match = re.search(r"\b(\d{1,3})\b", text)
    age = int(age_match.group(1)) if age_match else None
    normalized = text.lower()
    sex = None
    if re.search(r"\b(female|woman|girl|feminino|feminina|f)\b", normalized):
        sex = "female"
    elif re.search(r"\b(male|man|boy|masculino|masculina|m)\b", normalized):
        sex = "male"
    return age, sex


def _apply_last_question_answer(
    facts: dict,
    conversation_history: Optional[str],
    report: str,
) -> dict:
    if not conversation_history:
        return facts

    lines = [line.strip() for line in conversation_history.splitlines() if line.strip()]
    last_question = ""
    for line in reversed(lines):
        if "assistant:" in line.lower() or "triage question:" in line.lower():
            last_question = line
            break
    if not last_question:
        return facts

    question_text = last_question.split(":", 1)[-1].strip()
    return _apply_answer_for_question(facts, question_text, report)


def _apply_answer_for_question(facts: dict, question_text: str, answer: str) -> dict:
    normalized = _normalize_question(question_text)

    def missing(key: str) -> bool:
        return facts.get(key) in (None, "", [], {})

    if (
        "pain level" in normalized
        or "scale" in normalized
        or "1 to 10" in normalized
        or "1-10" in normalized
    ):
        if missing("pain_level"):
            level = _extract_pain_level(answer)
            if level is not None:
                facts["pain_level"] = level
            elif missing("pain_level_text"):
                facts["pain_level_text"] = answer
        return facts

    if "how long" in normalized or "duration" in normalized or "when did" in normalized:
        if missing("duration"):
            facts["duration"] = answer
        return facts

    if "age" in normalized and ("sex" in normalized or "gender" in normalized):
        age, sex = _extract_age_sex(answer)
        if missing("age") and age:
            facts["age"] = age
        if missing("sex") and sex:
            facts["sex"] = sex
        if missing("demographics_text") and answer:
            facts["demographics_text"] = answer
        return facts

    if "trigger" in normalized or "cause" in normalized or "what happened" in normalized or "doing when" in normalized:
        if missing("pain_cause"):
            facts["pain_cause"] = answer
        return facts

    if (
        "where" in normalized
        or "location" in normalized
        or "located" in normalized
        or "front" in normalized
        or "back" in normalized
        or "inside" in normalized
        or "outside" in normalized
    ):
        if missing("pain_location"):
            facts["pain_location"] = answer
        return facts

    if "swelling" in normalized or "bruising" in normalized or "bearing weight" in normalized:
        if missing("secondary_symptoms"):
            facts["secondary_symptoms"] = []
        if isinstance(facts.get("secondary_symptoms"), list) and answer:
            facts["secondary_symptoms"].append(answer)
        return facts

    return facts


def _apply_history_answers(facts: dict, conversation_history: Optional[str]) -> dict:
    if not conversation_history:
        return facts

    lines = [line.strip() for line in conversation_history.splitlines() if line.strip()]
    last_question = ""
    for line in lines:
        lower = line.lower()
        if lower.startswith("assistant:") or "triage question:" in lower:
            last_question = line.split(":", 1)[-1].strip()
            continue
        if lower.startswith("patient:") and last_question:
            answer = line.split(":", 1)[-1].strip()
            facts = _apply_answer_for_question(facts, last_question, answer)
            last_question = ""
    return facts


def _apply_triage_fact_answers(facts: dict, triage_facts: Optional[dict]) -> dict:
    if not triage_facts or not isinstance(triage_facts, dict):
        return facts
    answers = triage_facts.get("answers")
    if not isinstance(answers, list):
        return facts

    for entry in answers:
        if not isinstance(entry, dict):
            continue
        question = entry.get("question")
        answer = entry.get("answer")
        if not question or answer in (None, "", [], {}):
            continue
        facts = _apply_answer_for_question(facts, str(question), str(answer))
    return facts


def _build_nurse_summary(facts: dict) -> dict:
    return {
        "chief_complaint": facts.get("chief_complaint"),
        "pain_location": facts.get("pain_location"),
        "duration": facts.get("duration"),
        "pain_level": facts.get("pain_level"),
        "age": facts.get("age"),
        "sex": facts.get("sex"),
        "pain_cause": facts.get("pain_cause"),
        "secondary_symptoms": facts.get("secondary_symptoms", []),
        "red_flags": False,
        "needs_more_info": False,
        "questions_for_patient": [],
    }


def _rule_based_emergency_check(report: str, facts: dict) -> Optional[dict]:
    parts = [report]
    for value in facts.values():
        if isinstance(value, list):
            parts.extend([str(item) for item in value])
        elif value not in (None, "", [], {}):
            parts.append(str(value))
    normalized = " ".join(" ".join(parts).lower().split())
    if not normalized:
        return None

    chest_terms = (
        "chest pain",
        "chest pressure",
        "pressure in chest",
        "dor no peito",
        "pressao no peito",
    )
    stroke_terms = (
        "stroke",
        "avc",
        "face droop",
        "facial droop",
        "slurred speech",
        "arm weakness",
        "boca torta",
        "fala arrastada",
        "fraqueza no braco",
    )
    breathing_terms = (
        "shortness of breath",
        "difficulty breathing",
        "cannot breathe",
        "cant breathe",
        "gasping",
        "falta de ar",
        "dificuldade em respirar",
    )
    bleeding_terms = (
        "severe bleeding",
        "heavy bleeding",
        "uncontrolled bleeding",
        "hemorrhage",
        "hemorragia",
        "sangramento intenso",
    )
    consciousness_terms = (
        "loss of consciousness",
        "unconscious",
        "passed out",
        "fainted",
        "desmaio",
        "inconsciente",
    )

    def has_any(phrases: tuple[str, ...]) -> bool:
        return any(term in normalized for term in phrases)

    if has_any(chest_terms):
        return {
            "is_emergency": True,
            "emergency_type": "Cardiac",
            "recommended_action": "CALL 112/911 IMMEDIATELY",
            "reasoning": "Emergency red flag detected: chest pain.",
        }
    if has_any(stroke_terms):
        return {
            "is_emergency": True,
            "emergency_type": "Neurological",
            "recommended_action": "CALL 112/911 IMMEDIATELY",
            "reasoning": "Emergency red flag detected: stroke symptoms.",
        }
    if has_any(breathing_terms):
        return {
            "is_emergency": True,
            "emergency_type": "Respiratory",
            "recommended_action": "CALL 112/911 IMMEDIATELY",
            "reasoning": "Emergency red flag detected: severe breathing difficulty.",
        }
    if has_any(bleeding_terms):
        return {
            "is_emergency": True,
            "emergency_type": "Trauma",
            "recommended_action": "CALL 112/911 IMMEDIATELY",
            "reasoning": "Emergency red flag detected: severe bleeding.",
        }
    if has_any(consciousness_terms):
        return {
            "is_emergency": True,
            "emergency_type": "Neurological",
            "recommended_action": "CALL 112/911 IMMEDIATELY",
            "reasoning": "Emergency red flag detected: loss of consciousness.",
        }

    return None

class PatientInput(BaseModel):
    report: str
    conversation_history: Optional[str] = ""
    triage_facts: Optional[dict] = None

@router.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}

@router.post("/triage")
async def start_triage(data: PatientInput, db: Session = Depends(get_db)):
    try:
        report = _compact_text(data.report or "", 600)
        facts_state = _build_facts_state(report, data.triage_facts)
        facts_state = _apply_triage_fact_answers(facts_state, data.triage_facts)
        facts_state = _apply_history_answers(facts_state, data.conversation_history)
        facts_state = _apply_last_question_answer(
            facts_state,
            data.conversation_history,
            report,
        )

        emergency_rule = _rule_based_emergency_check(report, facts_state)
        if emergency_rule:
            return {
                "status": "CRITICAL_EMERGENCY",
                "safety_check": emergency_rule,
                "message": "CALL 112/911 IMMEDIATELY",
            }

        missing_question = _next_missing_question(facts_state)
        if missing_question:
            return {
                "status": "AWAITING_USER_REPLY",
                "nurse_questions": [missing_question],
                "message": f"Triage question: {missing_question}",
            }

        compact_facts = _compact_triage_facts(facts_state)
        facts_context = f"Triage facts: {compact_facts}" if compact_facts else ""

        compact_history = _compact_history(data.conversation_history or "")
        context_parts = [
            facts_context,
            f"Recent Q/A: {compact_history}" if compact_history else "",
            f"Latest reply: {report}",
        ]
        full_context = "\n".join([part for part in context_parts if part])

        safety_parts = [facts_context, f"Latest reply: {report}"]
        safety_context = "\n".join([part for part in safety_parts if part])

        safety_data = run_safety_check(safety_context)
        if safety_data.get("is_emergency"):
            return {
                "status": "CRITICAL_EMERGENCY",
                "safety_check": safety_data,
                "message": "CALL 112/911 IMMEDIATELY"
            }

        nurse_data = _build_nurse_summary(facts_state)

        doctor_data = run_doctor_diagnosis(nurse_data)
        run_rag_validation(doctor_data)
        medication_data = run_medication_safety(nurse_data, doctor_data)

        patient_message = medication_data.get("patient_friendly_response") if isinstance(medication_data, dict) else None

        return {
            "status": "COMPLETED_SAFELY",
            "safety_clearance": safety_data,
            "triage_summary": nurse_data,
            "patient_message": patient_message,
            "pharmacological_safety": medication_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
