from crewai import Crew, Process
from app.agents.safety import safety_agent, get_safety_task
from app.agents.nurse import triage_nurse, get_triage_task
from app.agents.doctor import diagnostic_doctor, get_diagnosis_task
from app.agents.rag import rag_agent, get_rag_task
from app.agents.medication import medication_agent, get_medication_task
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
    
    # Pergunta ao utilizador os sintomas no terminal
    relatorio_paciente = input("📝 Relatório do Paciente: ")
    
    if relatorio_paciente.strip():
        try:
            print("\n🛡️ 1. A iniciar verificação de segurança (Safety Check)...")
            # Se as tuas funções devolvem JSON string em vez de dict, 
            # podes precisar de ajustar o json.loads conforme o teu retorno.
            resultado_safety = run_safety_check(relatorio_paciente)
            print("Resultado Safety:", resultado_safety)
            
            print("\n📋 2. A iniciar triagem da Enfermeira (Nurse Triage)...")
            resultado_triagem = run_nurse_triage(relatorio_paciente)
            print("Resultado Triagem:", resultado_triagem)
            
            print("\n👨‍⚕️ 3. A iniciar diagnóstico do Médico (Doctor Diagnosis)...")
            resultado_medico = run_doctor_diagnosis(resultado_triagem)
            print("\n🎯 === DIAGNÓSTICO FINAL ===")
            print(resultado_medico)
            
        except Exception as e:
            print(f"\n❌ Ocorreu um erro durante a execução: {e}")
    else:
        print("❌ Relatório inválido ou vazio.")