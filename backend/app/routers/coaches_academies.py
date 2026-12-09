"""Coach and Sports Academy profiles, connections, endorsements, facilities, and unused slots routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    Academy,
    Athlete,
    Coach,
    CoachAthleteLink,
    Facility,
    Sport,
    User,
)

router = APIRouter(tags=["Coaches & Academies"])


@router.get("/coaches")
def list_coaches(
    sport_id: Optional[int] = None,
    state: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Coach)
    if sport_id:
        q = q.filter(Coach.sport_id == sport_id)
    if state:
        q = q.filter(Coach.state.ilike(f"%{state}%"))
    coaches = q.all()
    items = []
    for c in coaches:
        u = db.query(User).filter(User.id == c.user_id).first()
        sp = db.query(Sport).filter(Sport.id == c.sport_id).first() if c.sport_id else None
        ac = db.query(Academy).filter(Academy.id == c.academy_id).first() if c.academy_id else None
        items.append(
            {
                "id": c.id,
                "name": u.full_name if u else "",
                "sport_id": c.sport_id,
                "sport_name": sp.name if sp else "Multi-Sport",
                "academy_name": ac.name if ac else "Independent",
                "credentials": c.credentials,
                "certification_level": c.certification_level,
                "experience_years": c.experience_years,
                "bio": c.bio,
                "verification_status": c.verification_status,
                "state": c.state,
                "district": c.district,
            }
        )
    return {"coaches": items}


@router.get("/coaches/me")
def get_coach_dashboard(
    current_user: User = Depends(require_roles("coach")),
    db: Session = Depends(get_db),
):
    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    if not coach:
        raise HTTPException(status_code=404, detail="Coach profile not found")
    links = db.query(CoachAthleteLink).filter(CoachAthleteLink.coach_id == coach.id).all()
    connected = []
    for l in links:
        ath = db.query(Athlete).filter(Athlete.id == l.athlete_id).first()
        u = db.query(User).filter(User.id == ath.user_id).first() if ath else None
        sp = db.query(Sport).filter(Sport.id == ath.sport_id).first() if ath and ath.sport_id else None
        connected.append(
            {
                "link_id": l.id,
                "athlete_id": l.athlete_id,
                "athlete_name": u.full_name if u else "",
                "sport": sp.name if sp else "",
                "district": ath.district if ath else "",
                "verification_stage": ath.verification_stage if ath else "",
                "status": l.status,
                "endorsement_text": l.endorsement_text,
            }
        )
    sp = db.query(Sport).filter(Sport.id == coach.sport_id).first() if coach.sport_id else None
    return {
        "coach": {
            "id": coach.id,
            "name": current_user.full_name,
            "sport_name": sp.name if sp else "Multi-Sport",
            "credentials": coach.credentials,
            "certification_level": coach.certification_level,
            "experience_years": coach.experience_years,
            "verification_status": coach.verification_status,
            "bio": coach.bio,
            "state": coach.state,
            "district": coach.district,
        },
        "athletes": connected,
    }


@router.post("/coaches/connect/{coach_id}", status_code=201)
def request_coach_connection(
    coach_id: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not athlete or not coach:
        raise HTTPException(status_code=404, detail="Athlete or coach not found")

    existing = (
        db.query(CoachAthleteLink)
        .filter(CoachAthleteLink.coach_id == coach.id, CoachAthleteLink.athlete_id == athlete.id)
        .first()
    )
    if existing:
        return {"link_id": existing.id, "status": existing.status}

    link = CoachAthleteLink(coach_id=coach.id, athlete_id=athlete.id, status="pending")
    db.add(link)
    db.flush()
    create_notification(
        db,
        coach.user_id,
        "New Athlete Connection Request",
        f"{current_user.full_name} requested to connect with you for coaching.",
        category="coaching",
        link_path="/dashboard",
    )
    log_audit(db, current_user.id, "coach.connection_request", "coach_athlete_link", link.id)
    db.commit()
    return {"link_id": link.id, "status": link.status}


@router.patch("/coaches/connections/{link_id}")
def update_coach_connection(
    link_id: str,
    status_value: str,
    endorsement_text: str = "",
    current_user: User = Depends(require_roles("coach")),
    db: Session = Depends(get_db),
):
    if status_value not in {"active", "rejected"}:
        raise HTTPException(status_code=400, detail="Status must be 'active' or 'rejected'")
    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    link = db.query(CoachAthleteLink).filter(CoachAthleteLink.id == link_id, CoachAthleteLink.coach_id == coach.id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Connection request not found")

    link.status = status_value
    if endorsement_text:
        link.endorsement_text = endorsement_text

    athlete = db.query(Athlete).filter(Athlete.id == link.athlete_id).first()
    if athlete and status_value == "active":
        athlete.coach_id = coach.id
        create_notification(
            db,
            athlete.user_id,
            "Coach Connection Approved",
            f"{current_user.full_name} accepted your coaching connection.",
            category="coaching",
            link_path="/dashboard",
        )
    db.commit()
    return {"link_id": link.id, "status": link.status, "endorsement_text": link.endorsement_text}


@router.get("/academies")
def list_academies(
    state: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Academy)
    if state:
        q = q.filter(Academy.state.ilike(f"%{state}%"))
    academies = q.all()
    items = []
    for a in academies:
        facs = db.query(Facility).filter(Facility.academy_id == a.id).all()
        items.append(
            {
                "id": a.id,
                "name": a.name,
                "registration_number": a.registration_number,
                "state": a.state,
                "district": a.district,
                "address": a.address,
                "is_rural": a.is_rural,
                "verification_status": a.verification_status,
                "safety_certified": a.safety_certified,
                "safety_notes": a.safety_notes,
                "facilities_summary": a.facilities_summary,
                "sports_offered": a.sports_offered,
                "equipment_available": a.equipment_available,
                "facilities": [
                    {
                        "id": f.id,
                        "name": f.name,
                        "capacity": f.capacity,
                        "safety_verified": f.safety_verified,
                        "unused_slots": f.unused_slots_json,
                    }
                    for f in facs
                ],
            }
        )
    return {"academies": items}


@router.get("/academies/me")
def get_my_academy(
    current_user: User = Depends(require_roles("academy")),
    db: Session = Depends(get_db),
):
    academy = db.query(Academy).filter(Academy.user_id == current_user.id).first()
    if not academy:
        raise HTTPException(status_code=404, detail="Academy profile not found")
    facs = db.query(Facility).filter(Facility.academy_id == academy.id).all()
    athletes = db.query(Athlete).filter(Athlete.academy_id == academy.id).all()
    return {
        "academy": {
            "id": academy.id,
            "name": academy.name,
            "registration_number": academy.registration_number,
            "state": academy.state,
            "district": academy.district,
            "verification_status": academy.verification_status,
            "safety_certified": academy.safety_certified,
            "safety_notes": academy.safety_notes,
            "facilities_summary": academy.facilities_summary,
            "sports_offered": academy.sports_offered,
            "equipment_available": academy.equipment_available,
        },
        "facilities": [
            {
                "id": f.id,
                "name": f.name,
                "capacity": f.capacity,
                "safety_verified": f.safety_verified,
                "unused_slots": f.unused_slots_json,
            }
            for f in facs
        ],
        "enrolled_athletes_count": len(athletes),
    }


@router.post("/academies/facilities", status_code=201)
def create_facility(
    name: str,
    capacity: int = 20,
    day: str = "Friday",
    slot: str = "15:00 - 17:00",
    open_spots: int = 8,
    current_user: User = Depends(require_roles("academy")),
    db: Session = Depends(get_db),
):
    academy = db.query(Academy).filter(Academy.user_id == current_user.id).first()
    if not academy:
        raise HTTPException(status_code=404, detail="Academy profile not found")
    fac = Facility(
        academy_id=academy.id,
        name=name,
        capacity=capacity,
        safety_verified=academy.safety_certified,
        unused_slots_json=[{"day": day, "slot": slot, "open_spots": open_spots, "fee": "Community Access"}],
        state=academy.state,
        district=academy.district,
    )
    db.add(fac)
    db.commit()
    db.refresh(fac)
    return {
        "id": fac.id,
        "name": fac.name,
        "capacity": fac.capacity,
        "unused_slots": fac.unused_slots_json,
    }
