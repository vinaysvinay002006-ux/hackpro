"""Authentication, registration, password reset, profile, and admin user management routes."""

import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import create_notification, get_current_user, log_audit, require_roles
from app.core.security import create_access_token, hash_password, hash_token, verify_password
from app.db.session import get_db
from app.models import (
    Academy,
    Athlete,
    AthletePassport,
    AuditLog,
    Coach,
    GovernmentUser,
    Parent,
    PasswordResetToken,
    Role,
    Sponsor,
    User,
    UserSession,
)
from app.schemas import (
    LoginRequest,
    PasswordResetConfirmBody,
    PasswordResetRequestBody,
    RegisterRequest,
    UserProfileUpdate,
    UserSummary,
)

router = APIRouter(tags=["Authentication & Users"])


def serialize_user(user: User) -> UserSummary:
    return UserSummary(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        role=user.role.name,
        role_display=user.role.display_name,
        status=user.status,
        state=user.state,
        district=user.district,
    )


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email is already registered")

    role = db.query(Role).filter(Role.name == payload.role.strip().lower()).first()
    if not role:
        raise HTTPException(status_code=400, detail=f"Invalid role '{payload.role}'")

    # Prevent public self-registration as privileged admin/officers unless demo/dev seed; allow standard ecosystem roles
    if role.name in {"admin"}:
        raise HTTPException(status_code=403, detail="Platform Administrator accounts cannot be self-registered")

    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip(),
        role_id=role.id,
        status="active",
        state=payload.state.strip(),
        district=payload.district.strip(),
    )
    db.add(user)
    db.flush()

    if role.name == "athlete":
        ath = Athlete(
            user_id=user.id,
            sport_id=payload.sport_id,
            gender=payload.gender,
            age_category=payload.age_category,
            state=user.state,
            district=user.district,
            is_rural=payload.is_rural,
            is_minor=payload.is_minor,
            guardian_consent_status="pending" if payload.is_minor else "not_required",
            verification_stage="Profile Created",
        )
        db.add(ath)
        db.flush()
        code = f"ATH-IND-{secrets.token_hex(3).upper()}"
        db.add(AthletePassport(athlete_id=ath.id, passport_code=code))
    elif role.name == "parent":
        db.add(Parent(user_id=user.id, state=user.state, district=user.district))
    elif role.name == "coach":
        db.add(
            Coach(
                user_id=user.id,
                sport_id=payload.sport_id,
                credentials=payload.credentials or "Pending credential upload",
                state=user.state,
                district=user.district,
                verification_status="Profile Created",
            )
        )
    elif role.name == "academy":
        db.add(
            Academy(
                user_id=user.id,
                name=payload.organization_name or f"{user.full_name} Academy",
                registration_number=payload.registration_number,
                state=user.state,
                district=user.district,
                is_rural=payload.is_rural,
                verification_status="Profile Created",
            )
        )
    elif role.name == "sponsor":
        db.add(
            Sponsor(
                user_id=user.id,
                organization_name=payload.organization_name or user.full_name,
                registration_id=payload.registration_number,
                state=user.state,
                district=user.district,
                verification_status="Profile Created",
            )
        )
    elif role.name == "government":
        db.add(
            GovernmentUser(
                user_id=user.id,
                department=payload.department or "State Sports Department",
                designation=payload.designation or "Sports Officer",
                jurisdiction_level="district" if user.district else "state",
                assigned_state=user.state,
                assigned_district=user.district,
            )
        )

    jti = str(uuid.uuid4())
    tok = create_access_token(subject=user.id, role=role.name, jti=jti)
    db.add(UserSession(user_id=user.id, token_jti=jti, expires_at=tok["expires_at"]))
    create_notification(
        db,
        user.id,
        "Welcome to ATHLETIX",
        f"Your {role.display_name} account is active. Complete verification to unlock full network trust.",
        category="onboarding",
        link_path="/dashboard",
    )
    log_audit(db, user.id, "user.register", "user", user.id, {"role": role.name})
    db.commit()
    db.refresh(user)
    user = db.query(User).options(joinedload(User.role)).filter(User.id == user.id).first()

    return {
        "access_token": tok["token"],
        "token_type": "bearer",
        "expires_at": tok["expires_at"],
        "user": serialize_user(user),
    }


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).options(joinedload(User.role)).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.status != "active":
        raise HTTPException(status_code=403, detail=f"Account is currently '{user.status}'")

    jti = str(uuid.uuid4())
    tok = create_access_token(subject=user.id, role=user.role.name, jti=jti)
    db.add(UserSession(user_id=user.id, token_jti=jti, expires_at=tok["expires_at"]))
    log_audit(db, user.id, "user.login", "user", user.id, {"role": user.role.name})
    db.commit()

    return {
        "access_token": tok["token"],
        "token_type": "bearer",
        "expires_at": tok["expires_at"],
        "user": serialize_user(user),
    }


@router.post("/auth/logout")
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(UserSession).filter(
        UserSession.user_id == current_user.id,
        UserSession.revoked_at.is_(None),
    ).update({"revoked_at": datetime.now(timezone.utc)})
    log_audit(db, current_user.id, "user.logout", "user", current_user.id)
    db.commit()
    return {"message": "Logged out successfully"}


@router.post("/auth/password-reset/request")
def request_password_reset(payload: PasswordResetRequestBody, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.strip().lower()).first()
    if not user:
        return {"message": "If an account exists for this email, a reset token has been generated."}

    raw_token = secrets.token_urlsafe(24)
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        )
    )
    log_audit(db, user.id, "user.password_reset_request", "user", user.id)
    db.commit()
    return {
        "message": "Password reset token generated (displayed in development demo mode).",
        "demo_reset_token": raw_token,
    }


@router.post("/auth/password-reset/confirm")
def confirm_password_reset(payload: PasswordResetConfirmBody, db: Session = Depends(get_db)):
    hashed = hash_token(payload.token.strip())
    rec = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token_hash == hashed, PasswordResetToken.used_at.is_(None))
        .first()
    )
    if not rec or rec.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token")

    user = db.query(User).filter(User.id == rec.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.password_hash = hash_password(payload.new_password)
    rec.used_at = datetime.now(timezone.utc)
    log_audit(db, user.id, "user.password_reset_confirm", "user", user.id)
    db.commit()
    return {"message": "Password has been reset successfully"}


@router.get("/auth/me", response_model=UserSummary)
def get_me(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@router.put("/users/me", response_model=UserSummary)
def update_me(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        current_user.phone = payload.phone.strip()
    if payload.state is not None:
        current_user.state = payload.state.strip()
    if payload.district is not None:
        current_user.district = payload.district.strip()
    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)


@router.get("/users/admin/list")
def admin_list_users(
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).options(joinedload(User.role)).order_by(User.created_at.desc()).all()
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(30).all()
    return {
        "users": [serialize_user(u) for u in users],
        "audit_logs": [
            {
                "id": l.id,
                "actor_user_id": l.actor_user_id,
                "action": l.action,
                "entity_type": l.entity_type,
                "entity_id": l.entity_id,
                "details": l.details_json,
                "created_at": l.created_at,
            }
            for l in logs
        ],
    }


@router.patch("/users/admin/{user_id}/status")
def admin_update_status(
    user_id: str,
    status_value: str,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if status_value not in {"active", "suspended", "pending", "deactivated"}:
        raise HTTPException(status_code=400, detail="Invalid status value")
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    target.status = status_value
    log_audit(db, current_user.id, "admin.update_user_status", "user", target.id, {"status": status_value})
    db.commit()
    return {"id": target.id, "status": target.status}
