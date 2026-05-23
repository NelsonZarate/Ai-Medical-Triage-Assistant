from fastapi import HTTPException, APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from app.agents.crew import (
    run_safety_check, 
    run_nurse_triage, 
    run_doctor_diagnosis,
    run_rag_validation,
    run_medication_safety
)
from app.database.database_engine import get_db
from sqlalchemy.orm import Session

router = APIRouter()


def _normalize_question(text: str) -> str:
    return " ".join(text.lower().split())


def _select_next_question(questions: list[str], conversation_history: Optional[str]) -> Optional[str]:
    if not questions:
        return None
    if not conversation_history:
        return questions[0]

    history = _normalize_question(conversation_history)
    for question in questions:
        normalized = _normalize_question(question)
        if normalized and normalized not in history:
            return question

    return questions[0]

class PatientInput(BaseModel):
    report: str
    conversation_history: Optional[str] = ""

@router.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}

@router.post("/triage")
async def start_triage(data: PatientInput, db: Session = Depends(get_db)):
    try:
 
        full_context = f"Conversation History: {data.conversation_history}\nPatient's New Reply: {data.report}" if data.conversation_history else data.report

  
        safety_data = run_safety_check(full_context)
        if safety_data.get("is_emergency"):
            return {
                "status": "CRITICAL_EMERGENCY",
                "safety_check": safety_data,
                "message": "CALL 112/911 IMMEDIATELY"
            }

        nurse_data = run_nurse_triage(full_context)
        

        if nurse_data.get("needs_more_info"):
            questions = nurse_data.get("questions_for_patient", [])
            if not isinstance(questions, list):
                questions = []

            next_question = _select_next_question(questions, data.conversation_history)
            if next_question:
                nurse_questions = [next_question]
                message = f"Triage question: {next_question}"
            else:
                nurse_questions = []
                message = "I need more information to continue. Please detail symptoms, duration, intensity, and cause."

            return {
                "status": "AWAITING_USER_REPLY",
                "nurse_questions": nurse_questions,
                "message": message
            }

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
