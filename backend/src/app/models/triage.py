from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime
from app.database.db_models import TriageTable

class TriageCreate(BaseModel):
    """Contrato para criar uma nova triagem."""
    patient_name: str = Field(..., description="Nome completo do paciente", example="João Silva")
    symptoms: List[str] = Field(
        ..., 
        min_length=1, 
        description="Lista de sintomas recolhidos pela enfermeira",
        example=["Febre alta", "Tosse seca", "Dores no corpo"]
    )
    
    
class TriageResponse(BaseModel):
    """Contrato do que o Frontend recebe de volta."""
    id: str
    patient_name: str
    status: str 
    
    initial_symptoms: List[str]
    is_allowed: bool
    safety_observations: Optional[str] = None
    suggested_diagnosis: Optional[str] = None
    medication_warnings: Optional[dict[str, Any]] = None
    
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        
        
class AgentUpdate(BaseModel):
    is_allowed: bool
    reason: Optional[str] = None