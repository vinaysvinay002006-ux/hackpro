"""Sports Resource Exchange, Private Health & Wellness, Career Transition, Notifications, and Metadata routes."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    Academy,
    Athlete,
    CareerPathway,
    Mentorship,
    Notification,
    ResourceListing,
    ResourceRequest,
    Sport,
    User,
    WellnessRecord,
)
from app.schemas import ResourceCreateRequest, WellnessCreateRequest

router = APIRouter(tags=["Resource Exchange, Wellness & Careers"])


@router.get("/meta/sports")
def list_sports(db: Session = Depends(get_db)):
    sports = db.query(Sport).order_by(Sport.name.asc()).all()
    return {
        "sports": [
            {
                "id": s.id,
                "name": s.name,
                "category": s.category,
                "supports_ai_analysis": s.supports_ai_analysis,
                "description": s.description,
            }
            for s in sports
        ]
    }


@router.get("/meta/public-summary")
def public_platform_summary(db: Session = Depends(get_db)):
    return {
        "athletes_count": db.query(Athlete).count(),
        "academies_count": db.query(Academy).count(),
        "sports_count": db.query(Sport).count(),
    }


@router.get("/resources")
def list_resources(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(ResourceListing).order_by(ResourceListing.created_at.desc()).all()
    reqs = db.query(ResourceRequest).order_by(ResourceRequest.created_at.desc()).all()
    return {
        "resources": [
            {
                "id": r.id,
                "title": r.title,
                "category": r.category,
                "condition": r.condition,
                "quantity": r.quantity,
                "location": r.location,
                "status": r.status,
                "owner_user_id": r.owner_user_id,
            }
            for r in items
        ],
        "requests": [
            {
                "id": req.id,
                "resource_id": req.resource_id,
                "athlete_id": req.athlete_id,
                "status": req.status,
                "notes": req.notes,
                "handover_notes": req.handover_notes,
            }
            for req in reqs
        ],
    }


@router.post("/resources", status_code=201)
def create_resource_listing(
    payload: ResourceCreateRequest,
    current_user: User = Depends(require_roles("academy", "sponsor", "admin")),
    db: Session = Depends(get_db),
):
    academy = db.query(Academy).filter(Academy.user_id == current_user.id).first()
    res = ResourceListing(
        academy_id=academy.id if academy else None,
        owner_user_id=current_user.id,
        title=payload.title,
        category=payload.category,
        condition=payload.condition,
        quantity=payload.quantity,
        location=payload.location,
        status="available",
    )
    db.add(res)
    db.flush()
    log_audit(db, current_user.id, "resource.create_listing", "resource", res.id)
    db.commit()
    db.refresh(res)
    return {"id": res.id, "title": res.title, "status": res.status}


@router.post("/resources/{resource_id}/request", status_code=201)
def request_resource(
    resource_id: str,
    notes: str = "",
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    res = db.query(ResourceListing).filter(ResourceListing.id == resource_id).first()
    if not ath or not res:
        raise HTTPException(status_code=404, detail="Resource not found")

    req = ResourceRequest(resource_id=res.id, athlete_id=ath.id, status="requested", notes=notes)
    db.add(req)
    create_notification(
        db,
        res.owner_user_id,
        "Equipment Request Received",
        f"{current_user.full_name} requested '{res.title}'.",
        category="resource_exchange",
        link_path="/dashboard",
    )
    db.commit()
    db.refresh(req)
    return {"id": req.id, "status": req.status}


@router.patch("/resources/requests/{request_id}")
def update_resource_request(
    request_id: str,
    status_value: str,
    handover_notes: str = "",
    current_user: User = Depends(require_roles("academy", "sponsor", "admin")),
    db: Session = Depends(get_db),
):
    if status_value not in {"approved", "handed_over", "rejected"}:
        raise HTTPException(status_code=400, detail="Invalid resource request status")
    req = db.query(ResourceRequest).filter(ResourceRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    res = db.query(ResourceListing).filter(ResourceListing.id == req.resource_id).first()
    if res and res.owner_user_id != current_user.id and current_user.role.name != "admin":
        raise HTTPException(status_code=403, detail="Only the listing owner can approve this request")

    req.status = status_value
    req.handover_notes = handover_notes
    if status_value == "handed_over" and res and res.quantity > 0:
        res.quantity -= 1
        if res.quantity == 0:
            res.status = "allocated"
    ath = db.query(Athlete).filter(Athlete.id == req.athlete_id).first()
    if ath:
        create_notification(
            db,
            ath.user_id,
            f"Resource Request {status_value.replace('_', ' ').title()}",
            f"Your request for '{res.title if res else 'equipment'}' is now {status_value}.",
            category="resource_exchange",
            link_path="/dashboard",
        )
    db.commit()
    return {"id": req.id, "status": req.status, "handover_notes": req.handover_notes}


@router.get("/wellness/logs")
def get_private_wellness_logs(
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    logs = (
        db.query(WellnessRecord)
        .filter(WellnessRecord.athlete_id == ath.id)
        .order_by(WellnessRecord.record_date.desc())
        .all()
    )
    return {
        "disclaimer": "General self-reported recovery and sleep check-in only. Not a medical diagnosis system.",
        "logs": [
            {
                "id": l.id,
                "record_date": l.record_date,
                "training_hours": l.training_hours,
                "sleep_hours": l.sleep_hours,
                "fatigue_score": l.fatigue_score,
                "rest_notes": l.rest_notes,
            }
            for l in logs
        ],
    }


@router.post("/wellness/logs", status_code=201)
def add_private_wellness_log(
    payload: WellnessCreateRequest,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    rec = WellnessRecord(
        athlete_id=ath.id,
        record_date=payload.record_date or date.today(),
        training_hours=payload.training_hours,
        sleep_hours=payload.sleep_hours,
        fatigue_score=payload.fatigue_score,
        rest_notes=payload.rest_notes,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "record_date": rec.record_date, "fatigue_score": rec.fatigue_score}


@router.get("/careers/pathways")
def list_career_pathways(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    paths = db.query(CareerPathway).all()
    mentors = db.query(Mentorship).all()
    return {
        "disclaimer": "Career resources and mentorship connections support long-term planning; ATHLETIX does not guarantee job placements.",
        "pathways": [
            {
                "id": p.id,
                "title": p.title,
                "track": p.track,
                "summary": p.summary,
                "learning_resources": p.learning_resources,
                "certifications": p.certifications,
            }
            for p in paths
        ],
        "mentorships": [
            {
                "id": m.id,
                "mentor_name": m.mentor_name,
                "mentor_background": m.mentor_background,
                "sport": m.sport,
                "topic": m.topic,
                "status": m.status,
            }
            for m in mentors
        ],
    }


@router.post("/careers/mentorships/{mentorship_id}/connect")
def connect_with_mentor(
    mentorship_id: str,
    current_user: User = Depends(require_roles("athlete")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    m = db.query(Mentorship).filter(Mentorship.id == mentorship_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Mentorship not found")
    m.athlete_id = ath.id
    m.status = "connected"
    db.commit()
    return {"id": m.id, "status": m.status}


@router.get("/notifications")
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(40)
        .all()
    )
    return {
        "unread_count": sum(1 for n in items if not n.is_read),
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "category": n.category,
                "is_read": n.is_read,
                "created_at": n.created_at,
            }
            for n in items
        ],
    }


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    n = db.query(Notification).filter(Notification.id == notification_id, Notification.user_id == current_user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"id": n.id, "is_read": True}
