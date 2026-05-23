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
            return {
                "status": "AWAITING_USER_REPLY",
                "nurse_questions": nurse_data.get("questions_for_patient", []),
                "message": "The triage nurse needs a bit more information before passing you to the doctor."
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
