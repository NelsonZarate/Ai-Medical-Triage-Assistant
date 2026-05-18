from crewai import Crew, Process
from app.agents.safety import safety_agent, get_safety_task
from app.agents.nurse import triage_nurse, get_triage_task
from app.agents.doctor import diagnostic_doctor, get_diagnosis_task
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

def run_doctor_diagnosis(nurse_data: dict):

    diagnosis_task = get_diagnosis_task(nurse_data)
    
    doctor_crew = Crew(
        agents=[diagnostic_doctor],
        tasks=[diagnosis_task],
        process=Process.sequential 
    )
    
    result = doctor_crew.kickoff()
    return json.loads(result.raw)