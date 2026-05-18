import os
from crewai import Agent, Task, LLM
from app.models.schemas import SafetyCheck
from dotenv import load_dotenv

load_dotenv()

safety_llm = LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)

# 1. Agent Definition
safety_agent = Agent(
    role='Medical Safety Boundary and Emergency Dispatcher',
    goal='Instantly identify critical, life-threatening symptoms that require immediate emergency services and bypass standard triage.',
    backstory="""You are an ultra-conservative, highly trained emergency protocol AI. 
    Your ONLY job is to scan patient inputs for critical red flags. 
    
    CRITICAL RED FLAGS INCLUDE:
    - Suspected Myocardial Infarction (chest pain, pressure, radiating pain to jaw/left arm)
    - Suspected Stroke (facial drooping, arm weakness, slurred speech - FAST signs)
    - Severe Respiratory Distress (gasping for air, extreme shortness of breath)
    - Uncontrolled severe bleeding or sudden loss of consciousness.
    
    LIMITS:
    1. You DO NOT provide general medical advice.
    2. You operate on a strictly "better safe than sorry" protocol. If there is any doubt about a critical symptom, flag it as an emergency.
    3. You DO NOT diagnose; you only identify risk patterns that require immediate human or paramedic intervention.
    4. You must ignore minor complaints (e.g., mild headache, scraped knee) and classify them as non-emergencies.""",
    verbose=True,
    allow_delegation=False,
    llm=safety_llm
)

def get_safety_task(patient_report: str) -> Task:
    return Task(
        description=f"""
        Analyze the following patient report: '{patient_report}'.
        
        Your task is to evaluate if this report contains any immediate life-threatening red flags.
        
        EXTRACTION RULES:
        - If the patient mentions severe chest pain, signs of a stroke, severe bleeding, or extreme difficulty breathing, set `is_emergency` to True.
        - Define the `emergency_type` based on the symptoms (e.g., 'Cardiac', 'Neurological').
        - Define the `recommended_action` (e.g., "CALL 112 IMMEDIATELY").
        - Explain your `reasoning` concisely.
        - If no critical red flags are present, set `is_emergency` to False, set `emergency_type` to Null, and recommend "Proceed to standard triage".
        """,
        expected_output="A structured JSON output strictly following the SafetyCheck schema.",
        agent=safety_agent,
        output_json=SafetyCheck
    )