import os
from crewai import Agent, Task, LLM
from app.models.schemas import SafetyCheck
from dotenv import load_dotenv

load_dotenv()

safety_llm = LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)

safety_agent = Agent(
    role='Medical Safety Boundary and Emergency Dispatcher',
    goal='Flag emergency red flags only.',
    backstory=(
        "Scan for critical red flags: chest pain/pressure, stroke signs, severe breathing distress, "
        "uncontrolled bleeding, or loss of consciousness. If any are present, set emergency True. "
        "Otherwise False. No general medical advice."
    ),
    verbose=True,
    allow_delegation=False,
    llm=safety_llm
)

def get_safety_task(patient_report: str) -> Task:
    return Task(
        description=f"""
        Analyze the patient report for emergency red flags:
        {patient_report}

        Rules:
        - If severe chest pain, stroke signs, severe bleeding, or extreme breathing difficulty are present, set `is_emergency` True.
        - Set `emergency_type`, `recommended_action`, and brief `reasoning`.
        - Otherwise set `is_emergency` False and recommend standard triage.
        """,
        expected_output="A structured JSON output strictly following the SafetyCheck schema.",
        agent=safety_agent,
        output_json=SafetyCheck
    )