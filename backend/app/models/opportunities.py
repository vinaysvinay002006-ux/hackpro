"""Scholarships, competitions, trials, sports resource exchange, and career pathways ORM models."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.auth import new_uuid, utcnow


class Scholarship(Base):
    __tablename__ = "scholarships"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    provider_name: Mapped[str] = mapped_column(String(160), nullable=False)
    provider_type: Mapped[str] = mapped_column(String(60), nullable=False)  # government, private, csr, federation
    sport_focus: Mapped[str] = mapped_column(String(100), default="All Sports", nullable=False)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    required_documents: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    amount_inr: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deadline: Mapped[date] = mapped_column(Date, nullable=False)
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_url: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    last_updated: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ScholarshipApplication(Base):
    __tablename__ = "scholarship_applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    scholarship_id: Mapped[str] = mapped_column(ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(40), default="tracked_draft", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Competition(Base):
    __tablename__ = "competitions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    sport_id: Mapped[int | None] = mapped_column(ForeignKey("sports.id", ondelete="SET NULL"), nullable=True)
    level: Mapped[str] = mapped_column(String(60), nullable=False)  # District, State, National, Academy Trial
    state: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    venue: Mapped[str] = mapped_column(String(180), default="", nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    registration_deadline: Mapped[date] = mapped_column(Date, nullable=False)
    eligibility: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_trial: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    last_updated: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class CompetitionRegistration(Base):
    __tablename__ = "competition_registrations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    competition_id: Mapped[str] = mapped_column(ForeignKey("competitions.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(40), default="registered", nullable=False)
    selection_stage: Mapped[str] = mapped_column(String(80), default="Application Submitted", nullable=False)
    result_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ResourceListing(Base):
    __tablename__ = "resources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    academy_id: Mapped[str | None] = mapped_column(ForeignKey("academies.id", ondelete="SET NULL"), nullable=True)
    owner_user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False)  # Shoes, Sports Kit, Training Equipment, Protective Gear, Training Materials
    condition: Mapped[str] = mapped_column(String(40), nullable=False)  # New, Gently Used, Good
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    location: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="available", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ResourceRequest(Base):
    __tablename__ = "resource_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    resource_id: Mapped[str] = mapped_column(ForeignKey("resources.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id: Mapped[str] = mapped_column(ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), default="requested", nullable=False)  # requested, approved, handed_over, rejected
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    handover_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class CareerPathway(Base):
    __tablename__ = "career_pathways"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    track: Mapped[str] = mapped_column(String(80), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    learning_resources: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    certifications: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class Mentorship(Base):
    __tablename__ = "mentorships"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    mentor_name: Mapped[str] = mapped_column(String(140), nullable=False)
    mentor_background: Mapped[str] = mapped_column(Text, nullable=False)
    sport: Mapped[str] = mapped_column(String(80), nullable=False)
    athlete_id: Mapped[str | None] = mapped_column(ForeignKey("athletes.id", ondelete="SET NULL"), nullable=True)
    topic: Mapped[str] = mapped_column(String(160), default="Career & Transition Guidance", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
