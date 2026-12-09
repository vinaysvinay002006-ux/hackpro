"""Strictly isolated Women Athlete Safety module: SOS (simulated), safe journeys, and confidential reporting."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import JourneySession, Role, SafetyIncident, TrustedContact, User
from app.schemas import (
    JourneyStartRequest,
    SafetyContactCreate,
    SafetyIncidentCreate,
    SafetyIncidentUpdate,
)

router = APIRouter(prefix="/safety", tags=["Women Athlete Safety"])


@router.get("/trusted-contacts")
def list_trusted_contacts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contacts = db.query(TrustedContact).filter(TrustedContact.user_id == current_user.id).all()
    return {
        "contacts": [
            {
                "id": c.id,
                "name": c.name,
                "relationship_label": c.relationship_label,
                "phone": c.phone,
                "email": c.email,
            }
            for c in contacts
        ]
    }


@router.post("/trusted-contacts", status_code=201)
def add_trusted_contact(
    payload: SafetyContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = TrustedContact(user_id=current_user.id, **payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "name": c.name, "relationship_label": c.relationship_label, "phone": c.phone}


@router.get("/journeys/mine")
def list_my_journeys(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    journeys = (
        db.query(JourneySession)
        .filter(JourneySession.user_id == current_user.id)
        .order_by(JourneySession.created_at.desc())
        .all()
    )
    return {
        "journeys": [
            {
                "id": j.id,
                "origin": j.origin,
                "destination": j.destination,
                "eta_minutes": j.eta_minutes,
                "check_in_interval_minutes": j.check_in_interval_minutes,
                "consent_location_shared": j.consent_location_shared,
                "last_lat": j.last_lat if j.consent_location_shared else None,
                "last_lng": j.last_lng if j.consent_location_shared else None,
                "status": j.status,
                "is_simulated": j.is_simulated,
                "last_check_in_at": j.last_check_in_at,
                "created_at": j.created_at,
            }
            for j in journeys
        ]
    }


@router.post("/journeys", status_code=201)
def start_safe_journey(
    payload: JourneyStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    j = JourneySession(
        user_id=current_user.id,
        origin=payload.origin,
        destination=payload.destination,
        eta_minutes=payload.eta_minutes,
        check_in_interval_minutes=payload.check_in_interval_minutes,
        consent_location_shared=payload.consent_location_shared,
        last_lat=payload.last_lat if payload.consent_location_shared else None,
        last_lng=payload.last_lng if payload.consent_location_shared else None,
        status="active",
        is_simulated=True,
    )
    db.add(j)
    db.flush()
    log_audit(db, current_user.id, "safety.start_journey", "journey_session", j.id, {"consent_location_shared": j.consent_location_shared})
    db.commit()
    db.refresh(j)
    return {
        "id": j.id,
        "status": j.status,
        "is_simulated": True,
        "consent_location_shared": j.consent_location_shared,
        "notice": "Safe Journey tracking active (demonstration mode; no live external emergency dispatch).",
    }


@router.post("/journeys/{journey_id}/checkin")
def journey_checkin(
    journey_id: str,
    action: str = "safe",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    j = db.query(JourneySession).filter(JourneySession.id == journey_id, JourneySession.user_id == current_user.id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Journey session not found")

    j.last_check_in_at = datetime.now(timezone.utc)
    if action == "missed":
        j.status = "missed_checkin"
        safety_role = db.query(Role).filter(Role.name == "safety_officer").first()
        if safety_role:
            officers = db.query(User).filter(User.role_id == safety_role.id).all()
            for off in officers:
                create_notification(
                    db,
                    off.id,
                    "Missed Safe Journey Check-in (Demo Alert)",
                    f"User {current_user.full_name} missed check-in en route to {j.destination}.",
                    category="safety_alert",
                    link_path="/dashboard",
                )
    elif action == "complete":
        j.status = "completed"
    else:
        j.status = "checked_in_safe"

    db.commit()
    return {"id": j.id, "status": j.status, "last_check_in_at": j.last_check_in_at}


@router.post("/sos", status_code=201)
def trigger_simulated_sos(
    location: str = "Current Training Venue",
    note: str = "Simulated SOS alert triggered from ATHLETIX safety panel.",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    incident = SafetyIncident(
        reporter_user_id=current_user.id,
        category="Emergency SOS (Simulated)",
        title="SIMULATED SOS ALERT — Demonstration Mode",
        description=note,
        location=location,
        is_anonymous=False,
        is_sos_simulated=True,
        status="submitted",
    )
    db.add(incident)
    db.flush()
    safety_role = db.query(Role).filter(Role.name == "safety_officer").first()
    if safety_role:
        for off in db.query(User).filter(User.role_id == safety_role.id).all():
            create_notification(
                db,
                off.id,
                "SIMULATED Emergency SOS Triggered",
                f"{current_user.full_name} triggered a demo SOS at {location}.",
                category="safety_sos",
                link_path="/dashboard",
            )
    log_audit(db, current_user.id, "safety.sos_simulated", "safety_incident", incident.id)
    db.commit()
    db.refresh(incident)
    return {
        "incident_id": incident.id,
        "is_simulated": True,
        "message": "SIMULATED SOS logged and routed to Women Athlete Safety Officers only. No real emergency services (112/police) were contacted.",
    }


@router.post("/incidents", status_code=201)
def submit_confidential_incident(
    payload: SafetyIncidentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    incident = SafetyIncident(
        reporter_user_id=current_user.id,
        category=payload.category,
        title=payload.title,
        description=payload.description,
        location=payload.location,
        incident_date=payload.incident_date,
        is_anonymous=payload.is_anonymous,
        is_sos_simulated=False,
        status="submitted",
    )
    db.add(incident)
    db.flush()
    safety_role = db.query(Role).filter(Role.name == "safety_officer").first()
    if safety_role:
        for off in db.query(User).filter(User.role_id == safety_role.id).all():
            create_notification(
                db,
                off.id,
                "New Confidential Safety Report",
                f"Category: {payload.category} — requires confidential review.",
                category="safety_report",
                link_path="/dashboard",
            )
    log_audit(db, current_user.id, "safety.submit_incident", "safety_incident", incident.id, {"category": payload.category})
    db.commit()
    db.refresh(incident)
    return {
        "id": incident.id,
        "status": incident.status,
        "message": "Report encrypted/restricted to authorized Women Athlete Safety Officers only.",
    }


@router.get("/incidents/mine")
def get_my_safety_incidents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incidents = (
        db.query(SafetyIncident)
        .filter(SafetyIncident.reporter_user_id == current_user.id)
        .order_by(SafetyIncident.created_at.desc())
        .all()
    )
    return {
        "incidents": [
            {
                "id": inc.id,
                "category": inc.category,
                "title": inc.title,
                "description": inc.description,
                "location": inc.location,
                "is_anonymous": inc.is_anonymous,
                "is_sos_simulated": inc.is_sos_simulated,
                "status": inc.status,
                "officer_notes": inc.officer_notes,
                "created_at": inc.created_at,
            }
            for inc in incidents
        ]
    }


@router.get("/officer/dashboard")
def safety_officer_dashboard(
    current_user: User = Depends(require_roles("safety_officer")),
    db: Session = Depends(get_db),
):
    incidents = db.query(SafetyIncident).order_by(SafetyIncident.created_at.desc()).all()
    journeys = (
        db.query(JourneySession)
        .filter(JourneySession.status.in_(["active", "missed_checkin"]))
        .order_by(JourneySession.created_at.desc())
        .all()
    )
    inc_list = []
    for inc in incidents:
        reporter = db.query(User).filter(User.id == inc.reporter_user_id).first()
        inc_list.append(
            {
                "id": inc.id,
                "reporter_name": "Anonymous Athlete" if inc.is_anonymous else (reporter.full_name if reporter else "User"),
                "category": inc.category,
                "title": inc.title,
                "description": inc.description,
                "location": inc.location,
                "is_anonymous": inc.is_anonymous,
                "is_sos_simulated": inc.is_sos_simulated,
                "status": inc.status,
                "officer_notes": inc.officer_notes,
                "created_at": inc.created_at,
            }
        )

    j_list = []
    for j in journeys:
        u = db.query(User).filter(User.id == j.user_id).first()
        j_list.append(
            {
                "id": j.id,
                "athlete_name": u.full_name if u else "",
                "origin": j.origin,
                "destination": j.destination,
                "status": j.status,
                "consent_location_shared": j.consent_location_shared,
                "last_lat": j.last_lat if j.consent_location_shared else None,
                "last_lng": j.last_lng if j.consent_location_shared else None,
                "is_simulated": j.is_simulated,
                "last_check_in_at": j.last_check_in_at,
            }
        )
    return {"incidents": inc_list, "active_journeys": j_list}


@router.patch("/officer/incidents/{incident_id}")
def officer_update_incident(
    incident_id: str,
    payload: SafetyIncidentUpdate,
    current_user: User = Depends(require_roles("safety_officer")),
    db: Session = Depends(get_db),
):
    inc = db.query(SafetyIncident).filter(SafetyIncident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.status = payload.status
    inc.officer_notes = payload.officer_notes
    inc.assigned_officer_id = current_user.id
    log_audit(db, current_user.id, "safety_officer.update_incident", "safety_incident", inc.id, {"status": inc.status})
    db.commit()
    return {"id": inc.id, "status": inc.status, "officer_notes": inc.officer_notes}
