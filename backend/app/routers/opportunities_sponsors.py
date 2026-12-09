"""Scholarships, Competitions & Trials Hub, Opportunity Matching, and Sponsor Workflow routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.ai_bridge import rank_opportunities_for_athlete
from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    Academy,
    Athlete,
    Coach,
    Competition,
    CompetitionRegistration,
    Scholarship,
    ScholarshipApplication,
    Sponsor,
    Sponsorship,
    Sport,
    User,
)
from app.schemas import SponsorshipOfferCreate

router = APIRouter(tags=["Opportunities & Sponsors"])


@router.get("/opportunities/scholarships")
def list_scholarships(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Scholarship).order_by(Scholarship.deadline.asc()).all()
    return {
        "scholarships": [
            {
                "id": s.id,
                "title": s.title,
                "provider_name": s.provider_name,
                "provider_type": s.provider_type,
                "sport_focus": s.sport_focus,
                "eligibility": s.eligibility,
                "required_documents": s.required_documents,
                "amount_inr": s.amount_inr,
                "deadline": s.deadline,
                "source_name": s.source_name,
                "source_url": s.source_url,
                "last_updated": s.last_updated,
            }
            for s in items
        ]
    }


@router.post("/opportunities/scholarships/{scholarship_id}/apply", status_code=201)
def track_scholarship_application(
    scholarship_id: str,
    notes: str = "",
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    sch = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if not ath or not sch:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    existing = (
        db.query(ScholarshipApplication)
        .filter(ScholarshipApplication.scholarship_id == sch.id, ScholarshipApplication.athlete_id == ath.id)
        .first()
    )
    if existing:
        return {"application_id": existing.id, "status": existing.status}

    app = ScholarshipApplication(
        scholarship_id=sch.id,
        athlete_id=ath.id,
        status="tracked_submitted_checklist",
        notes=notes or "Tracked on ATHLETIX Hub (complete official portal submission if external).",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {"application_id": app.id, "status": app.status}


@router.get("/opportunities/competitions")
def list_competitions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comps = db.query(Competition).order_by(Competition.start_date.asc()).all()
    items = []
    for c in comps:
        sp = db.query(Sport).filter(Sport.id == c.sport_id).first() if c.sport_id else None
        items.append(
            {
                "id": c.id,
                "title": c.title,
                "sport_name": sp.name if sp else "Multi-Sport",
                "level": c.level,
                "state": c.state,
                "district": c.district,
                "venue": c.venue,
                "start_date": c.start_date,
                "end_date": c.end_date,
                "registration_deadline": c.registration_deadline,
                "eligibility": c.eligibility,
                "is_trial": c.is_trial,
                "source_name": c.source_name,
                "last_updated": c.last_updated,
            }
        )
    return {"competitions": items}


@router.post("/opportunities/competitions/{competition_id}/register", status_code=201)
def register_for_competition(
    competition_id: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    comp = db.query(Competition).filter(Competition.id == competition_id).first()
    if not ath or not comp:
        raise HTTPException(status_code=404, detail="Competition not found")

    existing = (
        db.query(CompetitionRegistration)
        .filter(CompetitionRegistration.competition_id == comp.id, CompetitionRegistration.athlete_id == ath.id)
        .first()
    )
    if existing:
        return {"registration_id": existing.id, "status": existing.status, "selection_stage": existing.selection_stage}

    reg = CompetitionRegistration(
        competition_id=comp.id,
        athlete_id=ath.id,
        status="registered",
        selection_stage="Application Submitted",
    )
    db.add(reg)
    db.commit()
    db.refresh(reg)
    return {"registration_id": reg.id, "status": reg.status, "selection_stage": reg.selection_stage}


@router.get("/opportunities/matches")
def get_matched_opportunities(
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    sp = db.query(Sport).filter(Sport.id == ath.sport_id).first() if ath.sport_id else None
    sport_name = sp.name if sp else "Athletics (Sprint & Track)"

    scholarships = [
        {"id": s.id, "title": s.title, "sport_focus": s.sport_focus, "amount_inr": s.amount_inr, "deadline": str(s.deadline)}
        for s in db.query(Scholarship).all()
    ]
    competitions = []
    for c in db.query(Competition).all():
        csp = db.query(Sport).filter(Sport.id == c.sport_id).first() if c.sport_id else None
        competitions.append(
            {
                "id": c.id,
                "title": c.title,
                "sport_name": csp.name if csp else "",
                "state": c.state,
                "district": c.district,
                "level": c.level,
            }
        )
    coaches = []
    for ch in db.query(Coach).all():
        cu = db.query(User).filter(User.id == ch.user_id).first()
        csp = db.query(Sport).filter(Sport.id == ch.sport_id).first() if ch.sport_id else None
        coaches.append(
            {
                "id": ch.id,
                "name": cu.full_name if cu else "",
                "sport_name": csp.name if csp else "",
                "verification_status": ch.verification_status,
                "state": ch.state,
            }
        )
    academies = [
        {
            "id": ac.id,
            "name": ac.name,
            "sports_offered": ac.sports_offered,
            "safety_certified": ac.safety_certified,
            "state": ac.state,
        }
        for ac in db.query(Academy).all()
    ]

    return rank_opportunities_for_athlete(
        athlete_sport=sport_name,
        athlete_state=ath.state,
        athlete_district=ath.district,
        verification_stage=ath.verification_stage,
        scholarships=scholarships,
        competitions=competitions,
        coaches=coaches,
        academies=academies,
    )


@router.get("/sponsors/me")
def get_sponsor_dashboard(
    current_user: User = Depends(require_roles("sponsor")),
    db: Session = Depends(get_db),
):
    sponsor = db.query(Sponsor).filter(Sponsor.user_id == current_user.id).first()
    if not sponsor:
        raise HTTPException(status_code=404, detail="Sponsor profile not found")

    offers = db.query(Sponsorship).filter(Sponsorship.sponsor_id == sponsor.id).order_by(Sponsorship.created_at.desc()).all()
    items = []
    total_committed = 0
    beneficiaries = set()
    for o in offers:
        ath = db.query(Athlete).filter(Athlete.id == o.athlete_id).first() if o.athlete_id else None
        au = db.query(User).filter(User.id == ath.user_id).first() if ath else None
        if o.status in {"accepted", "completed"}:
            total_committed += o.amount_inr
            if o.athlete_id:
                beneficiaries.add(o.athlete_id)
        items.append(
            {
                "id": o.id,
                "athlete_id": o.athlete_id,
                "athlete_name": au.full_name if au else "Academy / Program",
                "sponsorship_type": o.sponsorship_type,
                "title": o.title,
                "description": o.description,
                "amount_inr": o.amount_inr,
                "is_demo_commitment": o.is_demo_commitment,
                "status": o.status,
                "milestones": o.milestones_json,
                "impact_summary": o.impact_summary,
                "created_at": o.created_at,
            }
        )

    return {
        "sponsor": {
            "id": sponsor.id,
            "organization_name": sponsor.organization_name,
            "organization_type": sponsor.organization_type,
            "verification_status": sponsor.verification_status,
            "state": sponsor.state,
            "district": sponsor.district,
        },
        "offers": items,
        "impact_summary": {
            "total_demo_committed_inr": total_committed,
            "active_beneficiaries": len(beneficiaries),
            "offers_total": len(offers),
            "note": "Demo sponsorship commitments only — no real payment gateway transactions are executed.",
        },
    }


@router.post("/sponsors/offers", status_code=201)
def create_sponsorship_offer(
    payload: SponsorshipOfferCreate,
    current_user: User = Depends(require_roles("sponsor")),
    db: Session = Depends(get_db),
):
    sponsor = db.query(Sponsor).filter(Sponsor.user_id == current_user.id).first()
    if not sponsor:
        raise HTTPException(status_code=404, detail="Sponsor profile not found")

    if payload.athlete_id:
        ath = db.query(Athlete).filter(Athlete.id == payload.athlete_id).first()
        if not ath:
            raise HTTPException(status_code=404, detail="Target athlete not found")
    else:
        ath = None

    offer = Sponsorship(
        sponsor_id=sponsor.id,
        athlete_id=payload.athlete_id,
        academy_id=payload.academy_id,
        sponsorship_type=payload.sponsorship_type,
        title=payload.title,
        description=payload.description,
        amount_inr=payload.amount_inr,
        is_demo_commitment=True,
        status="offered",
        milestones_json=[
            {"title": "Offer Accepted & Onboarding", "status": "pending", "evidence": ""},
            {"title": "Equipment / Training Milestone", "status": "pending", "evidence": ""},
        ],
        impact_summary=f"Pending athlete acceptance ({payload.sponsorship_type} demo commitment).",
    )
    db.add(offer)
    db.flush()
    if ath:
        create_notification(
            db,
            ath.user_id,
            "New Sponsorship Offer Received",
            f"{sponsor.organization_name} sent a {payload.sponsorship_type} offer: {payload.title}",
            category="sponsorship",
            link_path="/dashboard",
        )
    log_audit(db, current_user.id, "sponsor.create_offer", "sponsorship", offer.id)
    db.commit()
    db.refresh(offer)
    return {"id": offer.id, "status": offer.status, "is_demo_commitment": True}


@router.patch("/sponsors/offers/{offer_id}/respond")
def athlete_respond_sponsorship(
    offer_id: str,
    decision: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    if decision not in {"accepted", "declined"}:
        raise HTTPException(status_code=400, detail="Decision must be 'accepted' or 'declined'")
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    offer = db.query(Sponsorship).filter(Sponsorship.id == offer_id, Sponsorship.athlete_id == ath.id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Sponsorship offer not found")

    offer.status = decision
    if decision == "accepted":
        milestones = list(offer.milestones_json or [])
        if milestones:
            milestones[0]["status"] = "completed"
            milestones[0]["evidence"] = f"Accepted by {current_user.full_name}"
        offer.milestones_json = milestones
        offer.impact_summary = f"Active demo support accepted by {current_user.full_name}."

    sponsor = db.query(Sponsor).filter(Sponsor.id == offer.sponsor_id).first()
    if sponsor:
        create_notification(
            db,
            sponsor.user_id,
            f"Sponsorship Offer {decision.title()}",
            f"{current_user.full_name} {decision} '{offer.title}'.",
            category="sponsorship",
            link_path="/dashboard",
        )
    log_audit(db, current_user.id, f"athlete.sponsorship_{decision}", "sponsorship", offer.id)
    db.commit()
    return {"id": offer.id, "status": offer.status}


@router.patch("/sponsors/offers/{offer_id}/milestone")
def update_sponsorship_milestone(
    offer_id: str,
    milestone_index: int = 1,
    status_value: str = "completed",
    evidence: str = "Milestone verified",
    current_user: User = Depends(require_roles("sponsor", "athlete")),
    db: Session = Depends(get_db),
):
    offer = db.query(Sponsorship).filter(Sponsorship.id == offer_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Sponsorship not found")
    milestones = list(offer.milestones_json or [])
    if 0 <= milestone_index < len(milestones):
        milestones[milestone_index]["status"] = status_value
        milestones[milestone_index]["evidence"] = evidence
        offer.milestones_json = milestones
        offer.impact_summary = f"Milestone '{milestones[milestone_index]['title']}' updated to {status_value}."
    db.commit()
    return {"id": offer.id, "milestones": offer.milestones_json, "impact_summary": offer.impact_summary}
