from pydantic import BaseModel, Field
from typing import List, Optional

class NurseSummary(BaseModel):
    chief_complaint: Optional[str] = Field(None, description="The patient's main complaint in a few words.")
    pain_location: Optional[str] = Field(None, description="Exact location of the pain or symptom.")
    duration: Optional[str] = Field(None, description="How long the patient has been experiencing the symptoms.")
    pain_level: Optional[int] = Field(None, description="Reported pain level (1 to 10). Null if not reported.")
    age: Optional[int] = Field(None, description="Patient age, if reported.")
    sex: Optional[str] = Field(None, description="Patient sex or gender, if reported.")
    pain_cause: Optional[str] = Field(None, description="Likely trigger or cause, such as trauma, exertion, or spontaneous onset.")
    secondary_symptoms: List[str] = Field(default_factory=list, description="Additional symptoms described by the patient.")
    red_flags: bool = Field(..., description="True if there are high-risk signs (e.g., severe shortness of breath, crushing chest pain, profuse bleeding).")
    needs_more_info: bool = Field(..., description="True if crucial information is missing (e.g., duration, pain level, cause of pain, age, or gender).")
    questions_for_patient: List[str] = Field(default_factory=list, description="List of 1 to 3 direct questions to ask the patient if needs_more_info is True.")

class SafetyCheck(BaseModel):
    is_emergency: bool = Field(..., description="True if life-threatening symptoms are detected (e.g., crushing chest pain, stroke signs, severe bleeding).")
    emergency_type: Optional[str] = Field(None, description="Category of emergency (e.g., 'Cardiac', 'Neurological', 'Trauma', 'Respiratory'). Null if not an emergency.")
    recommended_action: str = Field(..., description="Action to take. E.g., 'IMMEDIATELY CALL 112 / 911' or 'Proceed to standard triage'.")
    reasoning: str = Field(..., description="Brief explanation of why it is or isn't an emergency based strictly on the reported symptoms.")

class DiagnosticHypothesis(BaseModel):
    condition: str = Field(..., description="Name of the possible medical condition (e.g., 'Acute Bronchitis', 'Migraine').")
    confidence_score: int = Field(..., description="Confidence score from 1 to 100 representing the likelihood of this condition based on current data.")
    reasoning: str = Field(..., description="Brief medical explanation of why this condition is suspected, based strictly on the nurse's summary.")

class DoctorDiagnosis(BaseModel):
    hypotheses: List[DiagnosticHypothesis] = Field(..., description="Top 2 to 3 possible differential diagnoses, ranked by confidence.")
    recommended_questions: List[str] = Field(..., description="2 or 3 specific follow-up questions to ask the patient to narrow down the diagnosis.")
    recommended_tests: List[str] = Field(default_factory=list, description="Immediate medical tests that would help confirm the diagnosis (e.g., 'Complete Blood Count', 'Chest X-ray').")
    disclaimer: str = Field(..., description="A mandatory disclaimer stating this is an AI assessment and not a definitive medical diagnosis.")

class RagValidation(BaseModel):
    guideline_references: List[str] = Field(..., description="List of simulated guidelines cited (e.g., 'WHO guidelines on Respiratory Infections').")
    diagnosis_supported: bool = Field(..., description="True if the doctor's hypotheses are supported by standard medical guidelines.")
    evidence_based_adjustments: Optional[str] = Field(None, description="Any corrections or clinical nuances added based on guidelines. Null if none.")

class MedicationSafetyCheck(BaseModel):
    safe_otc_recommendations: List[str] = Field(default_factory=list, description="List of general Over-The-Counter (OTC) active ingredients (e.g., 'Paracetamol', 'Ibuprofen') safe for the suspected conditions.")
    contraindications_flagged: bool = Field(..., description="True if there are potential risks or interactions based on the patient's symptoms.")
    allergy_warnings: str = Field(..., description="Mandatory warning text reminding the patient to check for personal allergies before taking any OTC medication.")
    patient_friendly_response: str = Field(
        ..., 
        description="The final, empathetic, and easy-to-understand message written directly to the patient in Portuguese. It must first address the recommended safe OTC medication, then explain the possible conditions in simple terms, and end with the required safety warnings."
    )