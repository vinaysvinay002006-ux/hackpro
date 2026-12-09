"""Document upload, Verification Officer workflow, and AI Athlete Intelligence video analysis routes."""

import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.ai_bridge import (
    SUPPORTED_MOVEMENTS,
    analyze_training_video,
    inspect_document_for_review,
)
from app.core.config import get_settings
from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.db.session import get_db
from app.models import (
    AIReport,
    Academy,
    Achievement,
    Athlete,
    Coach,
    Document,
    Role,
    Sponsor,
    User,
    VerificationRequest,
)
from app.schemas import VerificationReviewRequest, VerificationSubmitRequest

router = APIRouter(tags=["Verification & AI Intelligence"])

ALLOWED_DOC_EXT = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".txt"}
ALLOWED_VIDEO_EXT = {".mp4", ".mov", ".avi", ".webm"}


@router.post("/documents/upload", status_code=201)
async def upload_document(
    document_type: str = Form("certificate"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    orig_name = file.filename or "upload.bin"
    ext = Path(orig_name).suffix.lower()
    if ext not in (ALLOWED_DOC_EXT | ALLOWED_VIDEO_EXT):
        raise HTTPException(status_code=400, detail=f"Unsupported file extension '{ext}'")

    raw_bytes = await file.read()
    if len(raw_bytes) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 50MB size limit")
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    checksum = hashlib.sha256(raw_bytes).hexdigest()
    dup_count = db.query(Document).filter(Document.sha256_checksum == checksum).count()

    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest_path = settings.upload_path / stored_name
    dest_path.write_bytes(raw_bytes)

    doc = Document(
        owner_user_id=current_user.id,
        document_type=document_type,
        original_filename=orig_name[:255],
        stored_filename=stored_name,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(raw_bytes),
        sha256_checksum=checksum,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    flag_status, flag_reason = inspect_document_for_review(dest_path, doc.mime_type, dup_count)
    return {
        "document_id": doc.id,
        "original_filename": doc.original_filename,
        "file_size_bytes": doc.file_size_bytes,
        "ai_flag_status": flag_status,
        "ai_flag_reason": flag_reason,
    }


@router.post("/verifications", status_code=201)
def submit_verification_request(
    payload: VerificationSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    flag_status, flag_reason = "clear", ""
    if payload.document_id:
        doc = db.query(Document).filter(Document.id == payload.document_id, Document.owner_user_id == current_user.id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Uploaded document not found")
        dup_count = db.query(Document).filter(Document.sha256_checksum == doc.sha256_checksum, Document.id != doc.id).count()
        flag_status, flag_reason = inspect_document_for_review(
            settings.upload_path / doc.stored_filename,
            doc.mime_type,
            dup_count,
        )

    target_id = payload.target_id or current_user.id
    req = VerificationRequest(
        requester_user_id=current_user.id,
        target_type=payload.target_type,
        target_id=target_id,
        title=payload.title,
        document_id=payload.document_id,
        status="pending",
        ai_flag_status=flag_status,
        ai_flag_reason=flag_reason,
    )
    db.add(req)
    db.flush()

    verif_role = db.query(Role).filter(Role.name == "verification_officer").first()
    if verif_role:
        for off in db.query(User).filter(User.role_id == verif_role.id).all():
            create_notification(
                db,
                off.id,
                "New Verification Submission",
                f"{current_user.full_name} submitted '{payload.title}' for review.",
                category="verification",
                link_path="/dashboard",
            )
    log_audit(db, current_user.id, "verification.submit", "verification_request", req.id, {"target_type": payload.target_type})
    db.commit()
    db.refresh(req)
    return {"id": req.id, "status": req.status, "ai_flag_status": req.ai_flag_status, "ai_flag_reason": req.ai_flag_reason}


@router.get("/verifications/mine")
def get_my_verifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reqs = (
        db.query(VerificationRequest)
        .filter(VerificationRequest.requester_user_id == current_user.id)
        .order_by(VerificationRequest.submitted_at.desc())
        .all()
    )
    return {
        "verifications": [
            {
                "id": r.id,
                "target_type": r.target_type,
                "title": r.title,
                "status": r.status,
                "review_notes": r.review_notes,
                "ai_flag_status": r.ai_flag_status,
                "ai_flag_reason": r.ai_flag_reason,
                "submitted_at": r.submitted_at,
                "reviewed_at": r.reviewed_at,
            }
            for r in reqs
        ]
    }


@router.post("/verifications/{req_id}/resubmit")
def resubmit_verification(
    req_id: str,
    document_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = (
        db.query(VerificationRequest)
        .filter(VerificationRequest.id == req_id, VerificationRequest.requester_user_id == current_user.id)
        .first()
    )
    if not req:
        raise HTTPException(status_code=404, detail="Verification request not found")
    if document_id:
        req.document_id = document_id
    req.status = "resubmitted"
    req.review_notes = ""
    db.commit()
    return {"id": req.id, "status": req.status}


@router.get("/verifications/queue")
def verification_officer_queue(
    current_user: User = Depends(require_roles("verification_officer", "admin")),
    db: Session = Depends(get_db),
):
    reqs = db.query(VerificationRequest).order_by(VerificationRequest.submitted_at.desc()).all()
    items = []
    for r in reqs:
        u = db.query(User).filter(User.id == r.requester_user_id).first()
        items.append(
            {
                "id": r.id,
                "requester_name": u.full_name if u else "",
                "requester_email": u.email if u else "",
                "target_type": r.target_type,
                "target_id": r.target_id,
                "title": r.title,
                "status": r.status,
                "review_notes": r.review_notes,
                "ai_flag_status": r.ai_flag_status,
                "ai_flag_reason": r.ai_flag_reason,
                "submitted_at": r.submitted_at,
                "reviewed_at": r.reviewed_at,
            }
        )
    return {"queue": items}


@router.post("/verifications/{req_id}/review")
def review_verification(
    req_id: str,
    payload: VerificationReviewRequest,
    current_user: User = Depends(require_roles("verification_officer", "admin")),
    db: Session = Depends(get_db),
):
    req = db.query(VerificationRequest).filter(VerificationRequest.id == req_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Verification request not found")

    req.status = payload.decision
    req.review_notes = payload.review_notes
    req.reviewer_user_id = current_user.id
    req.reviewed_at = datetime.now(timezone.utc)

    if payload.decision == "approved":
        ath = db.query(Athlete).filter(Athlete.user_id == req.requester_user_id).first()
        if req.target_type == "athlete_identity" and ath:
            ath.verification_stage = "Identity Verified"
        elif req.target_type in {"certificate", "achievement"} and ath:
            ach = db.query(Achievement).filter(Achievement.id == req.target_id).first()
            if ach:
                ach.verification_status = "Approved"
            ath.verification_stage = "Fully Verified Athlete" if ath.coach_id and ath.academy_id else "Achievement Verified"
        elif req.target_type == "coach_credential":
            ch = db.query(Coach).filter(Coach.user_id == req.requester_user_id).first()
            if ch:
                ch.verification_status = "Coach Verified"
        elif req.target_type == "academy_registration":
            ac = db.query(Academy).filter(Academy.user_id == req.requester_user_id).first()
            if ac:
                ac.verification_status = "Academy Verified"
        elif req.target_type == "sponsor_org":
            sp = db.query(Sponsor).filter(Sponsor.user_id == req.requester_user_id).first()
            if sp:
                sp.verification_status = "Verified Sponsor"

    create_notification(
        db,
        req.requester_user_id,
        f"Verification {payload.decision.title()}",
        f"'{req.title}' was {payload.decision}: {payload.review_notes}",
        category="verification",
        link_path="/dashboard",
    )
    log_audit(
        db,
        current_user.id,
        f"verification.{payload.decision}",
        "verification_request",
        req.id,
        {"notes": payload.review_notes},
    )
    db.commit()
    return {"id": req.id, "status": req.status, "review_notes": req.review_notes}


@router.get("/ai/supported-movements")
def list_supported_ai_movements(current_user: User = Depends(get_current_user)):
    return {"movements": SUPPORTED_MOVEMENTS}


@router.post("/ai/analyze-video", status_code=201)
async def analyze_video_endpoint(
    sport_key: str = Form("sprint_stride"),
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles("athlete", "coach")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    orig_name = file.filename or "training.mp4"
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_VIDEO_EXT:
        raise HTTPException(status_code=400, detail="Upload MP4, MOV, AVI, or WebM video for movement analysis")

    raw_bytes = await file.read()
    if len(raw_bytes) == 0 or len(raw_bytes) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Video file must be between 1 byte and 50MB")

    stored_name = f"vid_{uuid.uuid4().hex}{ext}"
    dest_path = settings.upload_path / stored_name
    dest_path.write_bytes(raw_bytes)

    doc = Document(
        owner_user_id=current_user.id,
        document_type="training_video",
        original_filename=orig_name[:255],
        stored_filename=stored_name,
        mime_type=file.content_type or "video/mp4",
        file_size_bytes=len(raw_bytes),
        sha256_checksum=hashlib.sha256(raw_bytes).hexdigest(),
    )
    db.add(doc)
    db.flush()

    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    if not ath:
        ath = db.query(Athlete).first()
    if not ath:
        raise HTTPException(status_code=404, detail="Athlete profile required")

    prev = (
        db.query(AIReport)
        .filter(AIReport.athlete_id == ath.id, AIReport.sport_key == sport_key)
        .order_by(AIReport.created_at.desc())
        .first()
    )
    try:
        analysis = analyze_training_video(
            dest_path,
            sport_key=sport_key,
            previous_metrics=prev.metrics_json if prev else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    rep = AIReport(
        athlete_id=ath.id,
        sport_key=analysis["sport_key"],
        video_document_id=doc.id,
        analysis_mode=analysis["analysis_mode"],
        metrics_json=analysis["metrics"],
        strengths_json=analysis["strengths"],
        improvements_json=analysis["improvements"],
        practice_goals_json=analysis["practice_goals"],
        limitations_note=analysis["limitations_note"],
    )
    db.add(rep)
    db.commit()
    db.refresh(rep)

    return {
        "id": rep.id,
        "sport_key": rep.sport_key,
        "analysis_mode": rep.analysis_mode,
        "metrics": rep.metrics_json,
        "strengths": rep.strengths_json,
        "improvements": rep.improvements_json,
        "practice_goals": rep.practice_goals_json,
        "limitations_note": rep.limitations_note,
        "created_at": rep.created_at,
    }


@router.get("/ai/reports")
def list_ai_reports(
    current_user: User = Depends(require_roles("athlete", "coach")),
    db: Session = Depends(get_db),
):
    ath = db.query(Athlete).filter(Athlete.user_id == current_user.id).first()
    q = db.query(AIReport)
    if ath:
        q = q.filter(AIReport.athlete_id == ath.id)
    reports = q.order_by(AIReport.created_at.desc()).all()
    return {
        "reports": [
            {
                "id": r.id,
                "sport_key": r.sport_key,
                "analysis_mode": r.analysis_mode,
                "metrics": r.metrics_json,
                "strengths": r.strengths_json,
                "improvements": r.improvements_json,
                "practice_goals": r.practice_goals_json,
                "limitations_note": r.limitations_note,
                "created_at": r.created_at,
            }
            for r in reports
        ]
    }
