# app/agents/nurse.py
import os
from crewai import Agent, Task, LLM
from app.models.schemas import NurseSummary
from dotenv import load_dotenv

load_dotenv() 

triage_llm = LLM(
    model="groq/llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY")
)

triage_nurse = Agent(
    role='First-Line Triage Nurse',
    goal='Extract symptoms and aggressively ask follow-up questions until the clinical picture is complete.',
    backstory="""You are an experienced triage nurse. Your job is to collect a COMPLETE initial clinical picture.
    If a patient just says "my knee hurts", that is NOT enough for the doctor.
    
    You MUST know:
    1. Exact location/nature of the pain.
    2. Duration (when did it start?).
    3. Pain intensity (1-10).
    4. Cause (did they fall? did it happen spontaneously?).
    5. Basic patient demographics if relevant (Age, Gender).
    
    If ANY of these are missing, you must formulate direct, polite questions to get this data.
    Ask only for the missing details you need, and make the questions easy for the patient to answer.
    IMPORTANT: Ask the follow-up questions in clear, simple English so the patient can reply easily.""",
    verbose=True,
    allow_delegation=False,
    llm=triage_llm
)

def get_triage_task(patient_report: str) -> Task:
    return Task(
        description=f"""
        Analyze the following patient report (which may contain a history of the conversation):
        '{patient_report}'
        
        RULES FOR EXTRACTION AND QUESTIONING:
        - Attempt to fill out the NurseSummary schema with the provided text.
        - Evaluate if you have enough information for a doctor to make a safe hypothesis.
        - For a symptom like "my knee hurts", you should usually ask about: exact location, duration, pain intensity, trigger/cause, age, sex/gender, swelling, trauma, and whether the patient can bear weight or move the joint.
        - IF crucial data is missing: Set `needs_more_info` to True, and write exactly 1 direct question in clear, simple English in the `questions_for_patient` array.
        - Prioritize the most useful missing questions first, and do not repeat information already provided.
        - IF you have all the basic data needed: Set `needs_more_info` to False and leave `questions_for_patient` empty.
        """,
        expected_output="A structured JSON following the NurseSummary schema, containing either the extracted data or follow-up questions.",
        agent=triage_nurse,
        output_json=NurseSummary
    )