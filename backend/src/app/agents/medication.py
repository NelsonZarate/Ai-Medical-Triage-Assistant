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
    goal='Recommend safe Over-The-Counter (OTC) relief, enforce strict warnings, and translate clinical findings into a warm, easy-to-understand message for the patient.',
    backstory="""You are a clinical pharmacist known for your incredible bedside manner and clear communication. 
    You are the final checkpoint. You take complex medical jargon from the doctor and turn it into a friendly, comforting, yet highly accurate and safe message for the patient.
    You only suggest safe OTC active ingredients and you never prescribe controlled drugs.""",
    verbose=True,
    allow_delegation=False,
    llm=medication_llm
)

def get_medication_task(nurse_summary: dict, doctor_diagnosis: dict) -> Task:
    return Task(
        description=f"""
        Analyze the patient's original symptoms and the doctor's clinical hypotheses to provide medication safety advice and the final patient response.
        
        Patient Symptoms: {nurse_summary}
        Doctor's Hypotheses: {doctor_diagnosis}
        
          YOUR MAIN TASK IS TO GENERATE THE `patient_friendly_response` IN CLEAR, SIMPLE ENGLISH.

          GUIDELINES FOR THE `patient_friendly_response`:
          1. Tone: Warm, empathetic, professional, and easy to understand (avoid complex medical jargon).
          2. Structure:
              - First, clearly recommend the safe Over-The-Counter (OTC) active ingredients (like Paracetamol or Ibuprofen) that are appropriate for the suspected condition.
              - Second, explain in very simple terms what is most likely happening (based on the doctor's hypotheses) and why, making it clear these are possibilities, not a definitive diagnosis.
              - Third, include clear warnings about allergies, interactions, and when the patient should see a real human doctor or seek emergency care.
              - Finally, end with a short, friendly line advising next steps the patient can take (e.g., rest, apply ice, see GP if worse).
          3. Language: Must be written entirely in clear, simple English.

          IMPORTANT: The `patient_friendly_response` is the text that will be shown directly to the patient. The structured JSON (MedicationSafetyCheck) should still be produced for internal/app use, but the API should return the `patient_friendly_response` as the primary user-facing output.

          Ensure all other fields in the MedicationSafetyCheck schema are also accurately filled.
        """,
        expected_output="A structured JSON containing safe OTC data and a beautifully written, patient-friendly final response in Portuguese.",
        agent=medication_agent,
        output_json=MedicationSafetyCheck
    )