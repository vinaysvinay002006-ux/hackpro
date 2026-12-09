"""Athlete profile, achievements, training records, discovery, and Digital Athlete Passport routes."""

import io
from datetime import date
from typing import Optional

import qrcode
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    Academy,
    Achievement,
    Athlete,
    AthletePassport,
    Coach,
    CoachAthleteLink,
    Competition,
    CompetitionRegistration,
    Document,
    Scholarship,
    ScholarshipApplication,
    Sponsorship,
    Sport,
    TrainingRecord,
    User,
)
from app.schemas import (
    AchievementCreate,
    AthleteProfileUpdate,
    PassportPrivacyUpdate,
    TrainingRecordCreate,
)

router = APIRouter(tags=["Athletes & Digital Passport"])


def _build_athlete_bundle(db: Session, athlete: Athlete) -> dict:
    user = db.query(User).filter(User.id == athlete.user_id).first()
    sport = db.query(Sport).filter(Sport.id == athlete.sport_id).first() if athlete.sport_id else None
    coach = db.query(Coach).filter(Coach.id == athlete.coach_id).first() if athlete.coach_id else None
    coach_user = db.query(User).filter(User.id == coach.user_id).first() if coach else None
    academy = db.query(Academy).filter(Academy.id == athlete.academy_id).first() if athlete.academy_id else None
    passport = db.query(AthletePassport).filter(AthletePassport.athlete_id == athlete.id).first()

    achievements = (
        db.query(Achievement).filter(Achievement.athlete_id == athlete.id).order_by(Achievement.created_at.desc()).all()
    )
    training = (
        db.query(TrainingRecord)
        .filter(TrainingRecord.athlete_id == athlete.id)
        .order_by(TrainingRecord.session_date.desc())
        .all()
    )
    endorsements = (
        db.query(CoachAthleteLink)
        .filter(CoachAthleteLink.athlete_id == athlete.id, CoachAthleteLink.status == "active")
        .all()
    )
    comp_regs = (
        db.query(CompetitionRegistration, Competition)
        .join(Competition, Competition.id == CompetitionRegistration.competition_id)
        .filter(CompetitionRegistration.athlete_id == athlete.id)
        .all()
    )
    schol_apps = (
        db.query(ScholarshipApplication, Scholarship)
        .join(Scholarship, Scholarship.id == ScholarshipApplication.scholarship_id)
        .filter(ScholarshipApplication.athlete_id == athlete.id)
        .all()
    )
    sponsorships = db.query(Sponsorship).filter(Sponsorship.athlete_id == athlete.id).all()

    return {
        "id": athlete.id,
        "user_id": athlete.user_id,
        "full_name": user.full_name if user else "",
        "email": user.email if user else "",
        "sport_id": athlete.sport_id,
        "sport_name": sport.name if sport else "Unassigned",
        "gender": athlete.gender,
        "age_category": athlete.age_category,
        "state": athlete.state,
        "district": athlete.district,
        "is_rural": athlete.is_rural,
        "is_minor": athlete.is_minor,
        "guardian_consent_status": athlete.guardian_consent_status,
        "verification_stage": athlete.verification_stage,
        "bio": athlete.bio,
        "milestones": athlete.milestones_json,
        "career_interests": athlete.career_interests,
        "coach": {
            "id": coach.id,
            "name": coach_user.full_name if coach_user else "",
            "credentials": coach.credentials,
            "verification_status": coach.verification_status,
        }
        if coach
        else None,
        "academy": {
            "id": academy.id,
            "name": academy.name,
            "district": academy.district,
            "state": academy.state,
            "verification_status": academy.verification_status,
            "safety_certified": academy.safety_certified,
        }
        if academy
        else None,
        "passport": {
            "passport_code": passport.passport_code,
            "share_achievements": passport.share_achievements,
            "share_certificates": passport.share_certificates,
            "share_competitions": passport.share_competitions,
            "share_endorsements": passport.share_endorsements,
            "share_academy": passport.share_academy,
            "share_location": passport.share_location,
            "share_training_progress": passport.share_training_progress,
        }
        if passport
        else None,
        "achievements": [
            {
                "id": a.id,
                "title": a.title,
                "event_name": a.event_name,
                "level": a.level,
                "medal_or_rank": a.medal_or_rank,
                "achieved_date": a.achieved_date,
                "verification_status": a.verification_status,
                "document_id": a.document_id,
            }
            for a in achievements
        ],
        "training_records": [
            {
                "id": t.id,
                "title": t.title,
                "plan_details": t.plan_details,
                "duration_minutes": t.duration_minutes,
                "intensity": t.intensity,
                "session_date": t.session_date,
                "coach_feedback": t.coach_feedback,
                "milestone_tag": t.milestone_tag,
                "completed": t.completed,
            }
            for t in training
        ],
        "endorsements": [
            {"id": e.id, "coach_id": e.coach_id, "endorsement_text": e.endorsement_text}
            for e in endorsements
            if e.endorsement_text
        ],
        "competitions": [
            {
                "registration_id": reg.id,
                "competition_id": comp.id,
                "title": comp.title,
                "level": comp.level,
                "start_date": comp.start_date,
                "status": reg.status,
                "selection_stage": reg.selection_stage,
                "result_summary": reg.result_summary,
            }
            for reg, comp in comp_regs
        ],
        "scholarships": [
            {
                "application_id": app.id,
                "scholarship_id": sch.id,
                "title": sch.title,
                "amount_inr": sch.amount_inr,
                "status": app.status,
            }
            for app, sch in schol_apps
        ],
        "sponsorships": [
            {
                "id": s.id,
                "title": s.title,
                "sponsorship_type": s.sponsorship_type,
                "amount_inr": s.amount_inr,
                "is_demo_commitment": s.is_demo_commitment,
                "status": s.status,
                "milestones": s.milestones_json,
                "impact_summary": s.impact_summary,
            }
            for s in sponsorships
        ],
    }


@router.get("/athletes/me")
def get_my_athlete_profile(
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=404, detail="Athlete profile not found")
    return _build_athlete_bundle(db, athlete)


@router.put("/athletes/me")
def update_my_athlete_profile(
    payload: AthleteProfileUpdate,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=404, detail="Athlete profile not found")

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(athlete, field, val)
    if payload.state is not None:
        current_user.state = payload.state
    if payload.district is not None:
        current_user.district = payload.district

    log_audit(db, current_user.id, "athlete.update_profile", "athlete", athlete.id)
    db.commit()
    return _build_athlete_bundle(db, athlete)


@router.get("/athletes/discover")
def discover_athletes(
    sport_id: Optional[int] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    verified_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Athlete)
    if sport_id:
        query = query.filter(Athlete.sport_id == sport_id)
    if state:
        query = query.filter(Athlete.state.ilike(f"%{state}%"))
    if district:
        query = query.filter(Athlete.district.ilike(f"%{district}%"))
    if verified_only:
        query = query.filter(
            Athlete.verification_stage.in_(
                ["Identity Verified", "Achievement Verified", "Fully Verified Athlete"]
            )
        )

    athletes = query.order_by(Athlete.created_at.desc()).all()
    results = []
    for a in athletes:
        u = db.query(User).filter(User.id == a.user_id).first()
        sp = db.query(Sport).filter(Sport.id == a.sport_id).first() if a.sport_id else None
        pp = db.query(AthletePassport).filter(AthletePassport.athlete_id == a.id).first()
        ach_count = db.query(Achievement).filter(Achievement.athlete_id == a.id).count()
        results.append(
            {
                "id": a.id,
                "full_name": u.full_name if u else "",
                "sport_name": sp.name if sp else "Multi-Sport",
                "age_category": a.age_category,
                "gender": a.gender,
                "state": a.state,
                "district": a.district,
                "is_rural": a.is_rural,
                "verification_stage": a.verification_stage,
                "passport_code": pp.passport_code if pp else "",
                "achievements_count": ach_count,
                "bio": a.bio,
            }
        )
    return {"athletes": results}


@router.post("/athletes/achievements", status_code=201)
def add_achievement(
    payload: AchievementCreate,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=404, detail="Athlete profile not found")

    ach = Achievement(
        athlete_id=athlete.id,
        title=payload.title,
        event_name=payload.event_name,
        level=payload.level,
        medal_or_rank=payload.medal_or_rank,
        achieved_date=payload.achieved_date,
        document_id=payload.document_id,
        verification_status="Pending",
    )
    db.add(ach)
    db.flush()
    log_audit(db, current_user.id, "athlete.add_achievement", "achievement", ach.id)
    db.commit()
    db.refresh(ach)
    return {
        "id": ach.id,
        "title": ach.title,
        "event_name": ach.event_name,
        "level": ach.level,
        "medal_or_rank": ach.medal_or_rank,
        "achieved_date": ach.achieved_date,
        "verification_status": ach.verification_status,
    }


@router.post("/athletes/training", status_code=201)
def add_training_record(
    payload: TrainingRecordCreate,
    current_user: User = Depends(require_roles("athlete", "coach")),
    db: Session = Depends(get_db),
):
    coach_id = None
    if current_user.role.name == "athlete":
        athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
        if not athlete:
            raise HTTPException(status_code=404, detail="Athlete not found")
        target_athlete_id = athlete.id
    else:
        coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
        if not coach or not payload.athlete_id:
            raise HTTPException(status_code=400, detail="Coach must specify athlete_id")
        link = (
            db.query(CoachAthleteLink)
            .filter(
                CoachAthleteLink.coach_id == coach.id,
                CoachAthleteLink.athlete_id == payload.athlete_id,
                CoachAthleteLink.status == "active",
            )
            .first()
        )
        if not link:
            raise HTTPException(status_code=403, detail="Coach is not connected with this athlete")
        target_athlete_id = payload.athlete_id
        coach_id = coach.id
        athlete = db.query(Athlete).filter(Athlete.id == target_athlete_id).first()
        if athlete:
            create_notification(
                db,
                athlete.user_id,
                "New Coach Training Plan",
                f"Coach assigned: {payload.title}",
                category="training",
                link_path="/dashboard",
            )

    rec = TrainingRecord(
        athlete_id=target_athlete_id,
        coach_id=coach_id,
        title=payload.title,
        plan_details=payload.plan_details,
        duration_minutes=payload.duration_minutes,
        intensity=payload.intensity,
        session_date=payload.session_date or date.today(),
        coach_feedback=payload.coach_feedback,
        milestone_tag=payload.milestone_tag,
        completed=payload.completed,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "title": rec.title,
        "plan_details": rec.plan_details,
        "duration_minutes": rec.duration_minutes,
        "intensity": rec.intensity,
        "session_date": rec.session_date,
        "coach_feedback": rec.coach_feedback,
        "milestone_tag": rec.milestone_tag,
        "completed": rec.completed,
    }


@router.patch("/athletes/training/{record_id}/complete")
def toggle_training_complete(
    record_id: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    rec = db.query(TrainingRecord).filter(TrainingRecord.id == record_id, TrainingRecord.athlete_id == athlete.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Training record not found")
    rec.completed = not rec.completed
    db.commit()
    return {"id": rec.id, "completed": rec.completed}


@router.get("/passports/me")
def get_my_passport(
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=404, detail="Athlete not found")
    return _build_athlete_bundle(db, athlete)


@router.put("/passports/me/privacy")
def update_passport_privacy(
    payload: PassportPrivacyUpdate,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    passport = db.query(AthletePassport).filter(AthletePassport.athlete_id == athlete.id).first()
    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    for k, v in payload.model_dump().items():
        setattr(passport, k, v)
    log_audit(db, current_user.id, "passport.update_privacy", "athlete_passport", passport.id, payload.model_dump())
    db.commit()
    return {"message": "Privacy preferences updated", "privacy": payload.model_dump()}


@router.get("/passports/public/{passport_code}")
def get_public_passport(passport_code: str, db: Session = Depends(get_db)):
    passport = db.query(AthletePassport).filter(AthletePassport.passport_code == passport_code).first()
    if not passport:
        raise HTTPException(status_code=404, detail="Digital Athlete Passport not found")

    athlete = db.query(Athlete).filter(Athlete.id == passport.athlete_id).first()
    user = db.query(User).filter(User.id == athlete.user_id).first()
    sport = db.query(Sport).filter(Sport.id == athlete.sport_id).first() if athlete.sport_id else None
    academy = db.query(Academy).filter(Academy.id == athlete.academy_id).first() if athlete.academy_id else None

    result = {
        "passport_code": passport.passport_code,
        "full_name": user.full_name if user else "",
        "sport": sport.name if sport else "Unassigned",
        "age_category": athlete.age_category,
        "verification_stage": athlete.verification_stage,
        "bio": athlete.bio,
        "milestones": athlete.milestones_json,
        "location": f"{athlete.district}, {athlete.state}" if passport.share_location else "Hidden by athlete",
        "academy": (
            {"name": academy.name, "verification_status": academy.verification_status}
            if passport.share_academy and academy
            else None
        ),
        "achievements": [],
        "certificates_count": 0,
        "competitions": [],
        "endorsements": [],
        "training_summary": None,
        "privacy_flags": {
            "share_achievements": passport.share_achievements,
            "share_certificates": passport.share_certificates,
            "share_competitions": passport.share_competitions,
            "share_endorsements": passport.share_endorsements,
            "share_academy": passport.share_academy,
            "share_location": passport.share_location,
            "share_training_progress": passport.share_training_progress,
        },
    }

    if passport.share_achievements:
        achs = db.query(Achievement).filter(Achievement.athlete_id == athlete.id).all()
        result["achievements"] = [
            {
                "title": a.title,
                "event_name": a.event_name,
                "level": a.level,
                "medal_or_rank": a.medal_or_rank,
                "verification_status": a.verification_status,
            }
            for a in achs
        ]
    if passport.share_certificates:
        result["certificates_count"] = (
            db.query(Document)
            .filter(Document.owner_user_id == athlete.user_id, Document.document_type.in_(["certificate", "achievement"]))
            .count()
        )
    if passport.share_competitions:
        regs = (
            db.query(CompetitionRegistration, Competition)
            .join(Competition, Competition.id == CompetitionRegistration.competition_id)
            .filter(CompetitionRegistration.athlete_id == athlete.id)
            .all()
        )
        result["competitions"] = [
            {"title": c.title, "level": c.level, "selection_stage": r.selection_stage, "result": r.result_summary}
            for r, c in regs
        ]
    if passport.share_endorsements:
        links = (
            db.query(CoachAthleteLink)
            .filter(CoachAthleteLink.athlete_id == athlete.id, CoachAthleteLink.status == "active")
            .all()
        )
        result["endorsements"] = [l.endorsement_text for l in links if l.endorsement_text]
    if passport.share_training_progress:
        total_sessions = db.query(TrainingRecord).filter(TrainingRecord.athlete_id == athlete.id).count()
        completed_sessions = (
            db.query(TrainingRecord)
            .filter(TrainingRecord.athlete_id == athlete.id, TrainingRecord.completed.is_(True))
            .count()
        )
        result["training_summary"] = {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
        }

    return result


@router.get("/passports/public/{passport_code}/qr")
def get_passport_qr_png(passport_code: str, db: Session = Depends(get_db)):
    passport = db.query(AthletePassport).filter(AthletePassport.passport_code == passport_code).first()
    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    verify_url = f"http://localhost:5173/passport/{passport_code}"
    img = qrcode.make(verify_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png")
