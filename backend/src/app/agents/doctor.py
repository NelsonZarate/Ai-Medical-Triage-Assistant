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
    goal='Provide differential diagnoses based on the nurse summary.',
    backstory=(
        "Use only the nurse data. Provide up to 3 differential diagnoses with confidence (1-100), "
        "2-3 follow-up questions, recommended tests, and a brief AI disclaimer. Do not invent facts."
    ),
    verbose=True,
    allow_delegation=False,
    llm=doctor_llm
)

def get_diagnosis_task(nurse_summary: dict) -> Task:
    return Task(
        description=f"""
        Analyze the nurse summary and generate a differential diagnosis:

        {nurse_summary}

        Rules:
        - Provide up to 3 likely conditions with confidence (1-100).
        - Ask 2-3 clarifying follow-up questions.
        - Include standard tests that would be ordered.
        - Follow the DoctorDiagnosis schema.
        """,
        expected_output="A structured JSON containing diagnostic hypotheses with confidence scores, follow-up questions, and a disclaimer.",
        agent=diagnostic_doctor,
        output_json=DoctorDiagnosis
    )