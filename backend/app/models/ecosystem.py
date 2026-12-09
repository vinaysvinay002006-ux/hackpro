"""Parent Connect, Sponsor, Sponsorship, and Government Authority ORM models."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.auth import new_uuid, utcnow


class Parent(Base):
    __tablename__ = "parents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    occupation: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(60), default="English", nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ParentAthleteLink(Base):
    __tablename__ = "parent_athlete_links"
    __table_args__ = (
        UniqueConstraint("parent_id", "athlete_id", name="uq_parent_athlete"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    parent_id: Mapped[str] = mapped_column(ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    relationship_type: Mapped[str] = mapped_column(String(50), default="Parent", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    guardian_consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    shared_sections: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "academy": True,
            "coach": True,
            "training_schedule": True,
            "competitions": True,
            "scholarships": True,
            "sponsorships": True,
            "balance_planner": True,
        },
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ParentCommunication(Base):
    __tablename__ = "parent_communications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    parent_id: Mapped[str] = mapped_column(ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    coach_id: Mapped[str | None] = mapped_column(ForeignKey("coaches.id", ondelete="SET NULL"), nullable=True, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False)
    message_type: Mapped[str] = mapped_column(String(40), default="message", nullable=False)
    subject: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    proposed_meeting_at: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    coach_reply: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class BalancePlanEntry(Base):
    __tablename__ = "balance_plan_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week: Mapped[str] = mapped_column(String(20), nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False)  # academic, training, competition, study, rest
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    time_slot: Mapped[str] = mapped_column(String(60), nullable=False)
    hours: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ConvinceProposal(Base):
    __tablename__ = "convince_proposals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    education_plan: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_monthly_expense_inr: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    scholarship_options: Mapped[str] = mapped_column(Text, default="", nullable=False)
    safety_arrangements: Mapped[str] = mapped_column(Text, default="", nullable=False)
    alternative_careers: Mapped[str] = mapped_column(Text, default="", nullable=False)
    athlete_note: Mapped[str] = mapped_column(Text, default="", nullable=False)
    parent_response: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="shared", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Sponsor(Base):
    __tablename__ = "sponsors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    organization_name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    organization_type: Mapped[str] = mapped_column(String(80), default="Corporate CSR", nullable=False)
    registration_id: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    website: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    focus_sports: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(40), default="Profile Created", nullable=False)
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Sponsorship(Base):
    __tablename__ = "sponsorships"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    sponsor_id: Mapped[str] = mapped_column(ForeignKey("sponsors.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str | None] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=True, index=True)
    academy_id: Mapped[str | None] = mapped_column(ForeignKey("academies.id", ondelete="SET NULL"), nullable=True)
    sponsorship_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    amount_inr: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_demo_commitment: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="offered", nullable=False)  # offered, accepted, declined, completed
    milestones_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    impact_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class GovernmentUser(Base):
    __tablename__ = "government_users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    department: Mapped[str] = mapped_column(String(160), nullable=False)
    designation: Mapped[str] = mapped_column(String(120), nullable=False)
    jurisdiction_level: Mapped[str] = mapped_column(String(40), default="state", nullable=False)  # national, state, district
    assigned_state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    assigned_district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
