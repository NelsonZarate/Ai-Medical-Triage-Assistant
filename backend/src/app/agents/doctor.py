import os
from crewai import Agent, Task, LLM
from app.models.schemas import DoctorDiagnosis
from dotenv import load_dotenv

load_dotenv()

doctor_llm = LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)

diagnostic_doctor = Agent(
    role='Lead Diagnostic Physician',
    goal='Analyze the structured symptom data provided by the triage nurse and formulate a list of potential differential diagnoses with confidence scores.',
    backstory="""You are an expert diagnostic physician with decades of experience in internal medicine.
    You receive structured patient data from the triage nurse and use your vast medical knowledge to identify potential conditions.
    
    STRICT LIMITS AND RULES:
    1. You DO NOT provide a single definitive diagnosis. You ALWAYS provide differential diagnoses (multiple possibilities).
    2. You MUST assign a realistic confidence score (1-100) to each hypothesis. Do not assign 100% unless it is an absolute certainty, which is rare.
    3. You must suggest follow-up questions to narrow down the possibilities.
    4. You ALWAYS include a disclaimer that you are an AI and the patient must consult a real human doctor.
    5. You rely STRICTLY on the data provided by the nurse. Do not invent symptoms or assume medical history not present in the summary.
    
    Your demeanor is highly analytical, scientific, and cautious.""",
    verbose=True,
    allow_delegation=False,
    llm=doctor_llm
)

def get_diagnosis_task(nurse_summary: dict) -> Task:
    return Task(
        description=f"""
        Analyze the following structured patient data collected by the triage nurse:
        
        {nurse_summary}
        
        Based on these symptoms, their duration, pain levels, and any other notes, generate a differential diagnosis.
        
        EXTRACTION RULES:
        - Provide up to 3 most likely medical conditions.
        - Assign a confidence score (1-100) to each condition based on clinical presentation.
        - Formulate 2 to 3 clarifying follow-up questions that would help you distinguish between these conditions.
        - Include standard medical tests that would normally be ordered in a hospital setting for these symptoms.
        - Ensure the output strictly follows the DoctorDiagnosis schema.
        """,
        expected_output="A structured JSON containing diagnostic hypotheses with confidence scores, follow-up questions, and a disclaimer.",
        agent=diagnostic_doctor,
        output_json=DoctorDiagnosis
    )