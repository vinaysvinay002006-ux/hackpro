"""FastAPI authentication, RBAC authorization, and audit helpers."""

from datetime import datetime, timezone
from typing import Callable, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, joinedload

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.auth import AuditLog, Notification, User, UserSession


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Validate Bearer JWT, confirm active session, and return active user."""
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials required",
        )

    payload = decode_access_token(credentials.credentials)
    if not payload or "sub" not in payload or "jti" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    session = (
        db.query(UserSession)
        .filter(UserSession.token_jti == payload["jti"], UserSession.revoked_at.is_(None))
        .first()
    )
    if not session or session.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or logged out",
        )

    user = (
        db.query(User)
        .options(joinedload(User.role))
        .filter(User.id == payload["sub"])
        .first()
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account status is '{user.status}'. Contact administrator.",
        )
    return user


def require_roles(*allowed_roles: str) -> Callable[[User], User]:
    """Dependency factory enforcing backend role-based access control."""

    def role_guard(current_user: User = Depends(get_current_user)) -> User:
        role_name = current_user.role.name if current_user.role else ""
        if role_name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{role_name}' is not authorized for this resource",
            )
        return current_user

    return role_guard


def log_audit(
    db: Session,
    actor_user_id: Optional[str],
    action: str,
    entity_type: str,
    entity_id: str,
    details: Optional[dict] = None,
) -> None:
    """Append an immutable audit log entry inside the current transaction."""
    db.add(
        AuditLog(
            actor_user_id=actor_user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details_json=details or {},
        )
    )


def create_notification(
    db: Session,
    user_id: str,
    title: str,
    message: str,
    category: str = "general",
    link_path: str = "",
) -> None:
    """Create an in-app notification for a target user."""
    db.add(
        Notification(
            user_id=user_id,
            title=title,
            message=message,
            category=category,
            link_path=link_path,
        )
    )
