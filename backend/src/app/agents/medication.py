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
    role='Pharmacological Safety & Patient Communication Specialist',
    goal='Recommend safe OTC relief and a short patient response.',
    backstory=(
        "You are a clinical pharmacist. Translate the doctor hypotheses into a friendly, safe message. "
        "Only suggest OTC active ingredients, include warnings, and advise when to see a doctor."
    ),
    verbose=True,
    allow_delegation=False,
    llm=medication_llm
)

def get_medication_task(nurse_summary: dict, doctor_diagnosis: dict) -> Task:
    return Task(
        description=f"""
        Use the nurse summary and doctor hypotheses to provide medication safety advice.

        Patient Symptoms: {nurse_summary}
        Doctor Hypotheses: {doctor_diagnosis}

        Guidelines for `patient_friendly_response`:
        - Warm, empathetic, and simple.
        - Recommend safe OTC active ingredients.
        - Explain possible conditions as possibilities, not a diagnosis.
        - Include allergy/interaction warnings and when to seek care.
        - End with a short next-step line.
        - Language: English only.
        - Follow the MedicationSafetyCheck schema.
        """,
        expected_output="A structured JSON containing safe OTC data and a clear, patient-friendly final response in English.",
        agent=medication_agent,
        output_json=MedicationSafetyCheck
    )