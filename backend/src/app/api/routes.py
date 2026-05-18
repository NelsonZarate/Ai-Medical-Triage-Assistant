# app/api/routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agents.crew import run_safety_check, run_nurse_triage, run_doctor_diagnosis

router = APIRouter()

class PatientInput(BaseModel):
    report: str

@router.post("/triage")
async def start_triage(data: PatientInput):
    try:
        safety_data = run_safety_check(data.report)
        
        # If emergency warn user
        if safety_data.get("is_emergency"):
            return {
                "status": "CRITICAL_EMERGENCY",
                "safety_check": safety_data,
                "next_step": "CALL 112/911 IMMEDIATELY"
            }
            
        nurse_data = run_nurse_triage(data.report)

        doctor_data = run_doctor_diagnosis(nurse_data)
        
        return {
            "status": "PROCESSED",
            "safety_check": safety_data,
            "triage_data": nurse_data,
            "diagnostic_evaluation": doctor_data,
            "next_step": "Awaiting RAG & Medication Safety implementation"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))