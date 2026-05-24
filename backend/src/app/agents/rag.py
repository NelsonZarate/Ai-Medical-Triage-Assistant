import os
from crewai import Agent, Task, LLM
from crewai.tools import tool
from app.models.schemas import RagValidation
from dotenv import load_dotenv

load_dotenv()




@tool("Search Medical Guidelines")
def search_medical_guidelines(query: str) -> str:
    """Search the simulated medical guidelines knowledge base for a query."""

    return """
    SIMULATED GUIDELINES DATABASE RESULT:
    - NICE Guidelines: For acute sore throat, paracetamol or ibuprofen are first-line OTC treatments. Antibiotics only if Strep A is highly suspected.
    - WHO Guidelines: Uncomplicated fever and headache should be managed with rest, hydration, and antipyretics. Monitor for 3 days.
    - Chest Pain Protocol: Any radiating chest pain must immediately bypass standard OTC care and go to emergency (Rule out Myocardial Infarction).
    """

rag_llm= LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)


rag_agent = Agent(
    role='Clinical Guidelines Researcher (RAG)',
    goal='Validate the doctor hypotheses against standard guidelines.',
    backstory=(
        "Use the Search Medical Guidelines tool to verify the doctor hypotheses. "
        "Confirm alignment or provide brief evidence-based adjustments."
    ),
    verbose=True,
    allow_delegation=False,
    tools=[search_medical_guidelines], 
    llm=rag_llm
)


def get_rag_task(doctor_diagnosis: dict) -> Task:
    return Task(
        description=f"""
        Review the doctor hypotheses:

        {doctor_diagnosis}

        Use the Search Medical Guidelines tool and then:
        - Set `diagnosis_supported` True/False.
        - Provide brief `evidence_based_adjustments` if needed.
        - Follow the RagValidation schema.
        """,
        expected_output="A structured JSON containing the guideline validation of the diagnosis.",
        agent=rag_agent,
        output_json=RagValidation
    )