"""Parent Connect: consent-gated parent-athlete links, balance planner, proposals, coach messages, and AI assistant."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.ai_bridge import answer_parent_question
from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    Academy,
    Athlete,
    BalancePlanEntry,
    Coach,
    Competition,
    CompetitionRegistration,
    ConvinceProposal,
    Parent,
    ParentAthleteLink,
    ParentCommunication,
    Scholarship,
    Sponsorship,
    Sport,
    TrainingRecord,
    User,
)
from app.schemas import (
    BalanceEntryCreate,
    ConvinceProposalCreate,
    ParentCommunicationCreate,
    ParentLinkRequest,
)

router = APIRouter(prefix="/parents", tags=["Parent Connect"])


@router.post("/link-athlete", status_code=201)
def link_parent_to_athlete(
    payload: ParentLinkRequest,
    current_user: User = Depends(require_roles("parent", "athlete")),
    db: Session = Depends(get_db),
):
    if current_user.role.name == "parent":
        parent = db.query(Parent).filter(Parent.user_id == current_user.id).first()
        ath_user = db.query(User).filter(User.email == payload.athlete_email.strip().lower()).first()
        athlete = db.query(Athlete).filter(Athlete.user_id == ath_user.id).first() if ath_user else None
        if not parent or not athlete:
            raise HTTPException(status_code=404, detail="Athlete email not found")
        link = (
            db.query(ParentAthleteLink)
            .filter(ParentAthleteLink.parent_id == parent.id, ParentAthleteLink.athlete_id == athlete.id)
            .first()
        )
        if not link:
            link = ParentAthleteLink(
                parent_id=parent.id,
                athlete_id=athlete.id,
                relationship_type=payload.relationship_type,
                status="pending" if not athlete.is_minor else "active",
                guardian_consent_given=payload.guardian_consent_given or athlete.is_minor,
            )
            db.add(link)
            if athlete.is_minor and payload.guardian_consent_given:
                athlete.guardian_consent_status = "granted"
            create_notification(
                db,
                athlete.user_id,
                "Parent Connect Invitation",
                f"{current_user.full_name} requested to link as {payload.relationship_type}.",
                category="parent_connect",
                link_path="/dashboard",
            )
            db.commit()
        return {"link_id": link.id, "status": link.status, "guardian_consent_given": link.guardian_consent_given}

    # Athlete inviting parent by email
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    parent_user = db.query(User).filter(User.email == payload.athlete_email.strip().lower()).first()
    parent = db.query(Parent).filter(Parent.user_id == parent_user.id).first() if parent_user else None
    if not athlete or not parent:
        raise HTTPException(status_code=404, detail="Parent account email not found")

    link = (
        db.query(ParentAthleteLink)
        .filter(ParentAthleteLink.parent_id == parent.id, ParentAthleteLink.athlete_id == athlete.id)
        .first()
    )
    if not link:
        link = ParentAthleteLink(
            parent_id=parent.id,
            athlete_id=athlete.id,
            relationship_type=payload.relationship_type,
            status="active",
            guardian_consent_given=True,
        )
        db.add(link)
        create_notification(
            db,
            parent.user_id,
            "Athlete Shared Development Plan",
            f"{current_user.full_name} invited you to Parent Connect.",
            category="parent_connect",
            link_path="/dashboard",
        )
        db.commit()
    return {"link_id": link.id, "status": link.status}


@router.patch("/links/{link_id}/approve")
def approve_parent_link(
    link_id: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    athlete = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    link = (
        db.query(ParentAthleteLink)
        .filter(ParentAthleteLink.id == link_id, ParentAthleteLink.athlete_id == athlete.id)
        .first()
    )
    if not link:
        raise HTTPException(status_code=404, detail="Parent link not found")
    link.status = "active"
    link.guardian_consent_given = True
    db.commit()
    return {"link_id": link.id, "status": link.status}


@router.get("/overview")
def parent_overview(
    current_user: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    parent = db.query(Parent).filter(Parent.user_id == current_user.id).first()
    if not parent:
        raise HTTPException(status_code=404, detail="Parent profile not found")

    links = db.query(ParentAthleteLink).filter(ParentAthleteLink.parent_id == parent.id).all()
    linked_athletes = []
    for ln in links:
        ath = db.query(Athlete).filter(Athlete.id == ln.athlete_id).first()
        if not ath:
            continue
        ath_user = db.query(User).filter(User.id == ath.user_id).first()
        sp = db.query(Sport).filter(Sport.id == ath.sport_id).first() if ath.sport_id else None
        is_authorized = ln.status == "active" or (ath.is_minor and ln.guardian_consent_given)

        coach = db.query(Coach).filter(Coach.id == ath.coach_id).first() if ath.coach_id else None
        coach_user = db.query(User).filter(User.id == coach.user_id).first() if coach else None
        academy = db.query(Academy).filter(Academy.id == ath.academy_id).first() if ath.academy_id else None

        if not is_authorized:
            linked_athletes.append(
                {
                    "link_id": ln.id,
                    "athlete_id": ath.id,
                    "athlete_name": ath_user.full_name if ath_user else "",
                    "status": ln.status,
                    "authorized": False,
                }
            )
            continue

        sections = ln.shared_sections or {}
        training = (
            db.query(TrainingRecord).filter(TrainingRecord.athlete_id == ath.id).order_by(TrainingRecord.session_date.desc()).all()
            if sections.get("training_schedule", True)
            else []
        )
        balance = (
            db.query(BalancePlanEntry).filter(BalancePlanEntry.athlete_id == ath.id).all()
            if sections.get("balance_planner", True)
            else []
        )
        proposals = db.query(ConvinceProposal).filter(ConvinceProposal.athlete_id == ath.id).order_by(ConvinceProposal.created_at.desc()).all()
        comps = (
            db.query(CompetitionRegistration, Competition)
            .join(Competition, Competition.id == CompetitionRegistration.competition_id)
            .filter(CompetitionRegistration.athlete_id == ath.id)
            .all()
            if sections.get("competitions", True)
            else []
        )
        scholarships = db.query(Scholarship).limit(5).all() if sections.get("scholarships", True) else []
        sponsorships = db.query(Sponsorship).filter(Sponsorship.athlete_id == ath.id).all() if sections.get("sponsorships", True) else []

        linked_athletes.append(
            {
                "link_id": ln.id,
                "athlete_id": ath.id,
                "athlete_name": ath_user.full_name if ath_user else "",
                "sport": sp.name if sp else "Multi-Sport",
                "verification_stage": ath.verification_stage,
                "location": f"{ath.district}, {ath.state}",
                "relationship_type": ln.relationship_type,
                "authorized": True,
                "coach": {
                    "id": coach.id,
                    "name": coach_user.full_name if coach_user else "",
                    "credentials": coach.credentials,
                    "verification_status": coach.verification_status,
                }
                if coach and sections.get("coach", True)
                else None,
                "academy": {
                    "id": academy.id,
                    "name": academy.name,
                    "verification_status": academy.verification_status,
                    "safety_certified": academy.safety_certified,
                    "safety_notes": academy.safety_notes,
                }
                if academy and sections.get("academy", True)
                else None,
                "training_schedule": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "session_date": t.session_date,
                        "duration_minutes": t.duration_minutes,
                        "coach_feedback": t.coach_feedback,
                        "completed": t.completed,
                    }
                    for t in training
                ],
                "balance_plan": [
                    {
                        "id": b.id,
                        "day_of_week": b.day_of_week,
                        "category": b.category,
                        "title": b.title,
                        "time_slot": b.time_slot,
                        "hours": b.hours,
                        "notes": b.notes,
                    }
                    for b in balance
                ],
                "proposals": [
                    {
                        "id": p.id,
                        "title": p.title,
                        "education_plan": p.education_plan,
                        "estimated_monthly_expense_inr": p.estimated_monthly_expense_inr,
                        "scholarship_options": p.scholarship_options,
                        "safety_arrangements": p.safety_arrangements,
                        "alternative_careers": p.alternative_careers,
                        "athlete_note": p.athlete_note,
                        "parent_response": p.parent_response,
                        "status": p.status,
                    }
                    for p in proposals
                ],
                "competitions": [
                    {"title": c.title, "level": c.level, "start_date": c.start_date, "stage": r.selection_stage}
                    for r, c in comps
                ],
                "scholarships": [
                    {"id": s.id, "title": s.title, "amount_inr": s.amount_inr, "deadline": s.deadline}
                    for s in scholarships
                ],
                "sponsorships": [
                    {"id": sp_item.id, "title": sp_item.title, "amount_inr": sp_item.amount_inr, "status": sp_item.status}
                    for sp_item in sponsorships
                ],
            }
        )

    comms = (
        db.query(ParentCommunication)
        .filter(ParentCommunication.parent_id == parent.id)
        .order_by(ParentCommunication.created_at.desc())
        .all()
    )
    return {
        "parent": {"id": parent.id, "name": current_user.full_name, "occupation": parent.occupation},
        "linked_athletes": linked_athletes,
        "communications": [
            {
                "id": c.id,
                "subject": c.subject,
                "message_type": c.message_type,
                "message": c.message,
                "proposed_meeting_at": c.proposed_meeting_at,
                "coach_reply": c.coach_reply,
                "status": c.status,
                "created_at": c.created_at,
            }
            for c in comms
        ],
    }


@router.post("/balance-plan", status_code=201)
def add_balance_plan_entry(
    payload: BalanceEntryCreate,
    current_user: User = Depends(require_roles("athlete", "parent")),
    db: Session = Depends(get_db),
):
    if current_user.role.name == "athlete":
        ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
        athlete_id = ath.id
    else:
        if not payload.athlete_id:
            raise HTTPException(status_code=400, detail="athlete_id required")
        athlete_id = payload.athlete_id

    entry = BalancePlanEntry(
        athlete_id=athlete_id,
        day_of_week=payload.day_of_week,
        category=payload.category,
        title=payload.title,
        time_slot=payload.time_slot,
        hours=payload.hours,
        notes=payload.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {
        "id": entry.id,
        "day_of_week": entry.day_of_week,
        "category": entry.category,
        "title": entry.title,
        "time_slot": entry.time_slot,
        "hours": entry.hours,
        "notes": entry.notes,
    }


@router.get("/balance-plan")
def get_my_balance_plan(
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    entries = db.query(BalancePlanEntry).filter(BalancePlanEntry.athlete_id == ath.id).all()
    proposals = db.query(ConvinceProposal).filter(ConvinceProposal.athlete_id == ath.id).order_by(ConvinceProposal.created_at.desc()).all()
    return {
        "entries": [
            {
                "id": e.id,
                "day_of_week": e.day_of_week,
                "category": e.category,
                "title": e.title,
                "time_slot": e.time_slot,
                "hours": e.hours,
                "notes": e.notes,
            }
            for e in entries
        ],
        "proposals": [
            {
                "id": p.id,
                "title": p.title,
                "education_plan": p.education_plan,
                "estimated_monthly_expense_inr": p.estimated_monthly_expense_inr,
                "scholarship_options": p.scholarship_options,
                "safety_arrangements": p.safety_arrangements,
                "alternative_careers": p.alternative_careers,
                "athlete_note": p.athlete_note,
                "parent_response": p.parent_response,
                "status": p.status,
            }
            for p in proposals
        ],
    }


@router.post("/proposal", status_code=201)
def create_convince_proposal(
    payload: ConvinceProposalCreate,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    prop = ConvinceProposal(athlete_id=ath.id, **payload.model_dump())
    db.add(prop)
    db.flush()
    links = db.query(ParentAthleteLink).filter(ParentAthleteLink.athlete_id == ath.id).all()
    for ln in links:
        par = db.query(Parent).filter(Parent.id == ln.parent_id).first()
        if par:
            create_notification(
                db,
                par.user_id,
                "New Development Proposal Shared",
                f"{current_user.full_name} shared '{payload.title}' via Convince with Confidence.",
                category="parent_connect",
                link_path="/dashboard",
            )
    log_audit(db, current_user.id, "athlete.share_convince_proposal", "convince_proposal", prop.id)
    db.commit()
    db.refresh(prop)
    return {"id": prop.id, "title": prop.title, "status": prop.status}


@router.post("/communications", status_code=201)
def send_parent_communication(
    payload: ParentCommunicationCreate,
    current_user: User = Depends(require_roles("parent")),
    db: Session = Depends(get_db),
):
    parent = db.query(Parent).filter(Parent.user_id == current_user.id).first()
    ath = db.query(Athlete).filter(Athlete.id == payload.athlete_id).first()
    if not parent or not ath:
        raise HTTPException(status_code=404, detail="Athlete not found")

    coach_id = payload.coach_id or ath.coach_id
    comm = ParentCommunication(
        parent_id=parent.id,
        coach_id=coach_id,
        athlete_id=ath.id,
        message_type=payload.message_type,
        subject=payload.subject,
        message=payload.message,
        proposed_meeting_at=payload.proposed_meeting_at,
    )
    db.add(comm)
    if coach_id:
        coach = db.query(Coach).filter(Coach.id == coach_id).first()
        if coach:
            create_notification(
                db,
                coach.user_id,
                f"Parent {payload.message_type.replace('_', ' ').title()}",
                f"{current_user.full_name}: {payload.subject}",
                category="parent_connect",
                link_path="/dashboard",
            )
    db.commit()
    db.refresh(comm)
    return {"id": comm.id, "status": comm.status}


@router.get("/communications/coach")
def coach_list_parent_communications(
    current_user: User = Depends(require_roles("coach")),
    db: Session = Depends(get_db),
):
    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    comms = (
        db.query(ParentCommunication)
        .filter(ParentCommunication.coach_id == coach.id)
        .order_by(ParentCommunication.created_at.desc())
        .all()
    )
    items = []
    for c in comms:
        par = db.query(Parent).filter(Parent.id == c.parent_id).first()
        pu = db.query(User).filter(User.id == par.user_id).first() if par else None
        items.append(
            {
                "id": c.id,
                "parent_name": pu.full_name if pu else "Parent",
                "message_type": c.message_type,
                "subject": c.subject,
                "message": c.message,
                "proposed_meeting_at": c.proposed_meeting_at,
                "coach_reply": c.coach_reply,
                "status": c.status,
            }
        )
    return {"communications": items}


@router.patch("/communications/{comm_id}/reply")
def coach_reply_parent(
    comm_id: str,
    reply_text: str,
    current_user: User = Depends(require_roles("coach")),
    db: Session = Depends(get_db),
):
    coach = db.query(Coach).filter(Coach.user_id == current_user.id).first()
    comm = db.query(ParentCommunication).filter(ParentCommunication.id == comm_id, ParentCommunication.coach_id == coach.id).first()
    if not comm:
        raise HTTPException(status_code=404, detail="Communication not found")
    comm.coach_reply = reply_text
    comm.status = "replied"
    par = db.query(Parent).filter(Parent.id == comm.parent_id).first()
    if par:
        create_notification(
            db,
            par.user_id,
            "Coach Replied to Your Message",
            f"Reply on '{comm.subject}' from Coach {current_user.full_name}.",
            category="parent_connect",
            link_path="/dashboard",
        )
    db.commit()
    return {"id": comm.id, "status": comm.status, "coach_reply": comm.coach_reply}


@router.post("/assistant")
def query_parent_assistant(
    question: str,
    current_user: User = Depends(get_current_user),
):
    return answer_parent_question(question)
