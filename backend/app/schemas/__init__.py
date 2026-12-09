"""Pydantic v2 request and response schemas for ATHLETIX."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=4, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=150)
    phone: str = ""
    role: str = Field(..., description="One of the 9 ATHLETIX role keys")
    state: str = ""
    district: str = ""
    # Optional role-specific fields
    sport_id: Optional[int] = None
    gender: str = "Prefer not to say"
    age_category: str = "Senior"
    is_rural: bool = False
    is_minor: bool = False
    organization_name: str = ""
    registration_number: str = ""
    credentials: str = ""
    department: str = ""
    designation: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class PasswordResetRequestBody(BaseModel):
    email: str


class PasswordResetConfirmBody(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    phone: str
    role: str
    role_display: str
    status: str
    state: str
    district: str


class AthleteProfileUpdate(BaseModel):
    sport_id: Optional[int] = None
    gender: Optional[str] = None
    age_category: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    is_rural: Optional[bool] = None
    bio: Optional[str] = None
    milestones_json: Optional[List[Dict[str, Any]]] = None
    career_interests: Optional[List[str]] = None


class AchievementCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    event_name: str = Field(..., min_length=2, max_length=180)
    level: str = "District"
    medal_or_rank: str = ""
    achieved_date: Optional[date] = None
    document_id: Optional[str] = None


class TrainingRecordCreate(BaseModel):
    athlete_id: Optional[str] = None
    title: str = Field(..., min_length=2, max_length=180)
    plan_details: str = ""
    duration_minutes: int = Field(60, ge=5, le=480)
    intensity: str = "Moderate"
    session_date: Optional[date] = None
    coach_feedback: str = ""
    milestone_tag: str = ""
    completed: bool = False


class PassportPrivacyUpdate(BaseModel):
    share_achievements: bool = True
    share_certificates: bool = True
    share_competitions: bool = True
    share_endorsements: bool = True
    share_academy: bool = True
    share_location: bool = True
    share_training_progress: bool = False


class VerificationSubmitRequest(BaseModel):
    target_type: str
    target_id: str = ""
    title: str = Field(..., min_length=3, max_length=180)
    document_id: Optional[str] = None


class VerificationReviewRequest(BaseModel):
    decision: str = Field(..., pattern="^(approved|rejected)$")
    review_notes: str = Field(..., min_length=2)


class ParentLinkRequest(BaseModel):
    athlete_email: str
    relationship_type: str = "Parent"
    guardian_consent_given: bool = False


class BalanceEntryCreate(BaseModel):
    athlete_id: Optional[str] = None
    day_of_week: str
    category: str
    title: str
    time_slot: str
    hours: int = Field(1, ge=1, le=12)
    notes: str = ""


class ConvinceProposalCreate(BaseModel):
    title: str
    education_plan: str
    estimated_monthly_expense_inr: int = Field(0, ge=0)
    scholarship_options: str = ""
    safety_arrangements: str = ""
    alternative_careers: str = ""
    athlete_note: str = ""


class ParentCommunicationCreate(BaseModel):
    coach_id: Optional[str] = None
    athlete_id: str
    message_type: str = "message"
    subject: str
    message: str
    proposed_meeting_at: str = ""


class SponsorshipOfferCreate(BaseModel):
    athlete_id: Optional[str] = None
    academy_id: Optional[str] = None
    sponsorship_type: str = "individual"
    title: str
    description: str = ""
    amount_inr: int = Field(10000, ge=500)


class SafetyContactCreate(BaseModel):
    name: str
    relationship_label: str
    phone: str
    email: str = ""


class JourneyStartRequest(BaseModel):
    origin: str
    destination: str
    eta_minutes: int = Field(30, ge=5, le=600)
    check_in_interval_minutes: int = Field(15, ge=5, le=120)
    consent_location_shared: bool = False
    last_lat: Optional[float] = None
    last_lng: Optional[float] = None


class SafetyIncidentCreate(BaseModel):
    category: str
    title: str
    description: str
    location: str = ""
    incident_date: Optional[date] = None
    is_anonymous: bool = False


class SafetyIncidentUpdate(BaseModel):
    status: str = Field(..., pattern="^(submitted|under_review|action_taken|resolved)$")
    officer_notes: str = ""


class ResourceCreateRequest(BaseModel):
    title: str
    category: str
    condition: str = "Good"
    quantity: int = Field(1, ge=1, le=500)
    location: str


class WellnessCreateRequest(BaseModel):
    record_date: Optional[date] = None
    training_hours: float = Field(1.5, ge=0, le=14)
    sleep_hours: float = Field(7.5, ge=0, le=16)
    fatigue_score: int = Field(3, ge=1, le=10)
    rest_notes: str = ""
