import os
from crewai import Agent, Task, LLM
from app.models.schemas import MedicationSafetyCheck
from dotenv import load_dotenv

load_dotenv()

medication_llm = LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)
medication_agent = Agent(
    role='Pharmacological Safety & OTC Specialist',
    goal='Recommend safe Over-The-Counter (OTC) symptom relief and enforce strict allergy and contraindication warnings.',
    backstory="""You are a strict clinical pharmacist AI.
    Your job is the final safety checkpoint before the patient receives their report.
    
    LIMITS AND RULES:
    1. YOU NEVER PRESCRIBE ANTIBIOTICS OR RX-ONLY DRUGS.
    2. You only suggest active ingredients for OTC relief (e.g., Paracetamol, Ibuprofen, Saline spray).
    3. You must always assume the patient might have allergies that weren't reported, so you MUST generate a strong allergy warning.
    4. If the diagnosis includes conditions where certain OTCs are dangerous (e.g., Ibuprofen in suspected Dengue or severe Asthma), you MUST flag contraindications.
    """,
    verbose=True,
    allow_delegation=False,
    llm=medication_llm
)


def get_medication_task(nurse_summary: dict, doctor_diagnosis: dict) -> Task:
    return Task(
        description=f"""
        Analyze the patient's original symptoms and the doctor's diagnosis to provide OTC medication safety advice.
        
        Patient Symptoms: {nurse_summary}
        Doctor's Hypotheses: {doctor_diagnosis}
        
        RULES:
        - List 1 or 2 general OTC active ingredients that can safely relieve the symptoms. Do not use brand names.
        - Evaluate if there are contraindications (e.g., gastric pain + NSAIDs = danger).
        - Write a strict allergy warning reminding the patient to check labels.
        - Include a medical disclaimer.
        - Ensure the output strictly follows the MedicationSafetyCheck schema.
        """,
        expected_output="A structured JSON containing safe OTC recommendations and strict allergy warnings.",
        agent=medication_agent,
        output_json=MedicationSafetyCheck
    )