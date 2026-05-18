# app/api/routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agents.crew import (
    run_safety_check, 
    run_nurse_triage, 
    run_doctor_diagnosis,
    run_rag_validation,
    run_medication_safety
)

router = APIRouter()

class PatientInput(BaseModel):
    report: str

@router.post("/triage")
async def start_triage(data: PatientInput):
    try:
        # 1. Safety Boundary
        safety_data = run_safety_check(data.report)
        if safety_data.get("is_emergency"):
            return {
                "status": "CRITICAL_EMERGENCY",
                "safety_check": safety_data,
                "message": "CALL 112/911 IMMEDIATELY"
            }
            
        # 2. Nurse Triage
        nurse_data = run_nurse_triage(data.report)
        
        # 3. Diagnostic Doctor
        doctor_data = run_doctor_diagnosis(nurse_data)
        
        # 4. RAG Validation
        rag_data = run_rag_validation(doctor_data)
        
        # 5. Medication Safety (Pharmacist)
        medication_data = run_medication_safety(nurse_data, doctor_data)
        
        # Final Output joining all the brains!
        return {
            "status": "COMPLETED_SAFELY",
            "safety_clearance": safety_data,
            "triage_summary": nurse_data,
            "diagnostic_evaluation": doctor_data,
            "clinical_guideline_validation": rag_data,
            "pharmacological_safety": medication_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))