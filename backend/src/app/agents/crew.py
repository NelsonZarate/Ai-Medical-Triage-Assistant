from crewai import Crew, Process
from app.agents.safety import safety_agent, get_safety_task
from app.agents.doctor import diagnostic_doctor, get_diagnosis_task
from app.agents.rag import rag_agent, get_rag_task
from app.agents.medication import medication_agent, get_medication_task
import json


def _build_nurse_summary_from_report(report: str) -> dict:
    return {
        "chief_complaint": report,
        "pain_location": None,
        "duration": None,
        "pain_level": None,
        "age": None,
        "sex": None,
        "pain_cause": None,
        "secondary_symptoms": [],
        "red_flags": False,
        "needs_more_info": False,
        "questions_for_patient": [],
    }


def run_safety_check(patient_report: str):
    safety_task = get_safety_task(patient_report)
    
    safety_crew = Crew(
        agents=[safety_agent],
        tasks=[safety_task],
        process=Process.sequential 
    )
    
    result = safety_crew.kickoff()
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

def run_rag_validation(doctor_data: dict):
    task = get_rag_task(doctor_data)
    crew = Crew(agents=[rag_agent], tasks=[task], process=Process.sequential)
    result = crew.kickoff()
    return json.loads(result.raw)

def run_medication_safety(nurse_data: dict, doctor_data: dict):

    task = get_medication_task(nurse_data, doctor_data)
    crew = Crew(agents=[medication_agent], tasks=[task], process=Process.sequential)
    result = crew.kickoff()
    return json.loads(result.raw)

if __name__ == "__main__":
    print("\n🩺 === ASSISTENTE DE TRIAGEM MÉDICA AI ===")
    print("Escreve os sintomas ou o relatório do paciente abaixo.")
    print("--------------------------------------------------")
    
    # Ask the user for symptoms in the terminal
    patient_input = input("📝 Patient Report: ")

    if patient_input.strip():
        try:
            print("\n🛡️ 1. Starting safety check...")
            safety_result = run_safety_check(patient_input)
            print("Safety Result:", safety_result)
            
            print("\n📋 2. Building nurse summary...")
            triage_result = _build_nurse_summary_from_report(patient_input)
            print("Triage Result:", triage_result)
            
            print("\n👨‍⚕️ 3. Starting doctor diagnosis...")
            doctor_result = run_doctor_diagnosis(triage_result)
            print("\n🎯 === FINAL DIAGNOSIS ===")
            print(doctor_result)
            
        except Exception as e:                    
            print(f"\n❌ An error occurred during execution: {e}")
    else:
        print("❌ Invalid or empty report.")