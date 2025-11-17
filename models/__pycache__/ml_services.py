from sqlalchemy.orm import Session
from models.models import Patient, Appointment, AppointmentStatus
from datetime import datetime, timedelta
from typing import List, Dict
 
 
class RiskLevel:
    BAIXO = "Baixo"
    MODERADO = "Moderado"
    ALTO = "Alto"
 
 
def calculate_patient_risk(db: Session, psychologist_id: int) -> List[Dict]:
    """
    Calcula o risco dos pacientes baseado em padrões de frequência
    """
    patients = db.query(Patient).filter(Patient.psychologist_id == psychologist_id).all()
    risk_analysis = []
 
    for patient in patients:
        appointments = db.query(Appointment).filter(
            Appointment.patient_id == patient.id,
            Appointment.psychologist_id == psychologist_id
        ).order_by(Appointment.date.desc()).all()
 
        if not appointments:
            continue
 
        # Métricas para análise
        metrics = _extract_patient_metrics(appointments)
 
        # Calcula score de risco (0–100)
        risk_score = _calculate_risk_score(metrics)
 
        # Determina nível de risco
        risk_level = _determine_risk_level(risk_score)
 
        # Identifica razão principal do risco
        risk_reason = _identify_risk_reason(metrics)
 
        risk_analysis.append({
            "id": patient.id,
            "patient": patient.name,
            "risk": risk_level,
            "risk_score": risk_score,
            "reason": risk_reason,
            "last_appointment": appointments[0].date.isoformat() if appointments else None,
            "metrics": metrics
        })
 
    # Ordena por score de risco (maior risco primeiro)
    return sorted(risk_analysis, key=lambda x: x["risk_score"], reverse=True)
 
 
def _extract_patient_metrics(appointments: List[Appointment]) -> Dict:
    """
    Extrai métricas relevantes dos agendamentos
    """
    now = datetime.now().date()
 
    # Separa por status
    completed = [apt for apt in appointments if apt.status == AppointmentStatus.CONCLUIDO]
    missed = [apt for apt in appointments if apt.status == AppointmentStatus.NAO_COMPARECEU]
    canceled = [apt for apt in appointments if apt.status == AppointmentStatus.CANCELADO]
    upcoming = [apt for apt in appointments if apt.date.date() > now]
 
    metrics = {
        "total": len(appointments),
        "completed": len(completed),
        "missed": len(missed),
        "canceled": len(canceled),
        "upcoming": len(upcoming),
        "last_appointment_days": (now - appointments[0].date.date()).days if appointments else None
    }
 
    return metrics
 