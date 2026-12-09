"""Sports, academies, facilities, coaches, athletes, passports, and training ORM models."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.auth import new_uuid, utcnow


class Sport(Base):
    __tablename__ = "sports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    supports_ai_analysis: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class Academy(Base):
    __tablename__ = "academies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    registration_number: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False, index=True)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False, index=True)
    address: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_rural: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(40), default="Profile Created", nullable=False)
    safety_certified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    safety_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    facilities_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sports_offered: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    equipment_available: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    facilities: Mapped[list["Facility"]] = relationship("Facility", back_populates="academy", cascade="all, delete-orphan")


class Facility(Base):
    __tablename__ = "facilities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    academy_id: Mapped[str] = mapped_column(ForeignKey("academies.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    sport_id: Mapped[int | None] = mapped_column(ForeignKey("sports.id", ondelete="SET NULL"), nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    safety_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    unused_slots_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    academy: Mapped["Academy"] = relationship("Academy", back_populates="facilities")


class Coach(Base):
    __tablename__ = "coaches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    academy_id: Mapped[str | None] = mapped_column(ForeignKey("academies.id", ondelete="SET NULL"), nullable=True)
    sport_id: Mapped[int | None] = mapped_column(ForeignKey("sports.id", ondelete="SET NULL"), nullable=True)
    credentials: Mapped[str] = mapped_column(Text, default="", nullable=False)
    certification_level: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    experience_years: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="", nullable=False)
    verification_status: Mapped[str] = mapped_column(String(40), default="Profile Created", nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False, index=True)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Athlete(Base):
    __tablename__ = "athletes"
    __table_args__ = (
        Index("ix_athletes_discovery", "sport_id", "state", "district", "verification_stage"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    sport_id: Mapped[int | None] = mapped_column(ForeignKey("sports.id", ondelete="SET NULL"), nullable=True)
    coach_id: Mapped[str | None] = mapped_column(ForeignKey("coaches.id", ondelete="SET NULL"), nullable=True)
    academy_id: Mapped[str | None] = mapped_column(ForeignKey("academies.id", ondelete="SET NULL"), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    gender: Mapped[str] = mapped_column(String(30), default="Prefer not to say", nullable=False)
    age_category: Mapped[str] = mapped_column(String(40), default="Senior", nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    is_rural: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_minor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    guardian_consent_status: Mapped[str] = mapped_column(String(30), default="not_required", nullable=False)
    verification_stage: Mapped[str] = mapped_column(String(50), default="Profile Created", nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="", nullable=False)
    milestones_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    career_interests: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    passport: Mapped["AthletePassport | None"] = relationship("AthletePassport", back_populates="athlete", uselist=False, cascade="all, delete-orphan")
    achievements: Mapped[list["Achievement"]] = relationship("Achievement", back_populates="athlete", cascade="all, delete-orphan")


class AthletePassport(Base):
    __tablename__ = "athlete_passports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), unique=True, nullable=False)
    passport_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    share_achievements: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_certificates: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_competitions: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_endorsements: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_academy: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_location: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    share_training_progress: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    athlete: Mapped["Athlete"] = relationship("Athlete", back_populates="passport")


class Achievement(Base):
    __tablename__ = "achievements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    event_name: Mapped[str] = mapped_column(String(180), nullable=False)
    level: Mapped[str] = mapped_column(String(60), default="District", nullable=False)
    medal_or_rank: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    achieved_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    verification_status: Mapped[str] = mapped_column(String(40), default="Pending", nullable=False)
    document_id: Mapped[str | None] = mapped_column(ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    athlete: Mapped["Athlete"] = relationship("Athlete", back_populates="achievements")


class TrainingRecord(Base):
    __tablename__ = "training_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    coach_id: Mapped[str | None] = mapped_column(ForeignKey("coaches.id", ondelete="SET NULL"), nullable=True)
    sport_id: Mapped[int | None] = mapped_column(ForeignKey("sports.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    plan_details: Mapped[str] = mapped_column(Text, default="", nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    intensity: Mapped[str] = mapped_column(String(40), default="Moderate", nullable=False)
    session_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    coach_feedback: Mapped[str] = mapped_column(Text, default="", nullable=False)
    milestone_tag: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class CoachAthleteLink(Base):
    __tablename__ = "coach_athlete_links"
    __table_args__ = (
        UniqueConstraint("coach_id", "athlete_id", name="uq_coach_athlete"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    coach_id: Mapped[str] = mapped_column(ForeignKey("coaches.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    endorsement_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    consent_scope: Mapped[str] = mapped_column(String(80), nullable=False)
    granted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
