from crewai import Crew, Process
from app.agents.safety import safety_agent, get_safety_task
from app.agents.nurse import triage_nurse, get_triage_task
from app.agents.doctor import diagnostic_doctor, get_diagnosis_task
from app.agents.rag import rag_agent, get_rag_task
from app.agents.medication import medication_agent, get_medication_task
import json


def _ask_follow_up_questions(questions: list[str]) -> dict:
    answers = []
    for question in questions:
        answer = input(f"{question} ").strip()
        if answer:
            answers.append(f"{question} {answer}")
    return {
        "follow_up_answers": answers,
    }


def _build_follow_up_context(initial_report: str, follow_up_payload: dict) -> str:
    return (
        f"Initial patient report: {initial_report}\n"
        f"Follow-up answers: {json.dumps(follow_up_payload, ensure_ascii=False)}"
    )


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
            
            print("\n📋 2. Starting nurse triage...")
            triage_context = patient_input
            triage_result = None

            for round_idx in range(3):
                triage_result = run_nurse_triage(triage_context)

                if not triage_result.get("needs_more_info"):
                    break

                questions = triage_result.get("questions_for_patient", [])
                if not questions:
                    break

                print("\nThe nurse needs more information before continuing:")
                for q in questions:
                    print(f"- {q}")

                follow_up_payload = _ask_follow_up_questions(questions)
                triage_context = _build_follow_up_context(triage_context, follow_up_payload)

                if round_idx < 2:
                    print("\n🔁 Re-running triage with additional answers...")

            if triage_result is None or triage_result.get("needs_more_info"):
                print("\n❌ Still missing information after follow-up questions.")
                print("Pending questions:", [] if triage_result is None else triage_result.get("questions_for_patient", []))
                raise ValueError("Triage incomplete after follow-up.")

            print("Triage Result:", triage_result)
            
            print("\n👨‍⚕️ 3. Starting doctor diagnosis...")
            doctor_result = run_doctor_diagnosis(triage_result)
            print("\n🎯 === FINAL DIAGNOSIS ===")
            print(doctor_result)
            
        except Exception as e:                    
            print(f"\n❌ An error occurred during execution: {e}")
    else:
        print("❌ Invalid or empty report.")