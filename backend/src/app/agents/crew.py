from crewai import Crew, Process
from app.agents.safety import safety_agent, get_safety_task
from app.agents.nurse import triage_nurse, get_triage_task
import json

def run_safety_check(patient_report: str):
    safety_task = get_safety_task(patient_report)
    
    safety_crew = Crew(
        agents=[safety_agent],
        tasks=[safety_task],
        process=Process.sequential 
    )
    
    result = safety_crew.kickoff()
    return json.loads(result.raw)

def run_nurse_triage(patient_report: str):
    triage_task = get_triage_task(patient_report)
    
    nurse_crew = Crew(
        agents=[triage_nurse],
        tasks=[triage_task],
        process=Process.sequential 
    )
    
    result = nurse_crew.kickoff()
    return json.loads(result.raw)