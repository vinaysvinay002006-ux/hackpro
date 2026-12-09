"""Government Authority Dashboard: jurisdiction-scoped aggregated statistics, Gap Map, and authorized exports."""

import csv
import io
from collections import Counter
from typing import Optional

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.deps import log_audit, require_roles
from app.db.session import get_db
from app.models import Academy, Athlete, Coach, Facility, GovernmentUser, Scholarship, Sponsorship, Sport, User

router = APIRouter(prefix="/government", tags=["Government Authority"])


def _compute_analytics(
    db: Session,
    gov_profile: GovernmentUser | None,
    state_filter: Optional[str],
    district_filter: Optional[str],
    sport_id: Optional[int],
) -> dict:
    # Enforce jurisdiction boundaries for government users
    effective_state = state_filter
    effective_district = district_filter
    jurisdiction_note = "National Aggregated View (Admin)"

    if gov_profile:
        if gov_profile.jurisdiction_level == "state" and gov_profile.assigned_state:
            effective_state = gov_profile.assigned_state
            jurisdiction_note = f"State Jurisdiction: {effective_state}"
        elif gov_profile.jurisdiction_level == "district" and gov_profile.assigned_district:
            effective_state = gov_profile.assigned_state
            effective_district = gov_profile.assigned_district
            jurisdiction_note = f"District Jurisdiction: {effective_district}, {effective_state}"

    ath_q = db.query(Athlete)
    ac_q = db.query(Academy)
    ch_q = db.query(Coach)

    if effective_state:
        ath_q = ath_q.filter(Athlete.state.ilike(effective_state))
        ac_q = ac_q.filter(Academy.state.ilike(effective_state))
        ch_q = ch_q.filter(Coach.state.ilike(effective_state))
    if effective_district:
        ath_q = ath_q.filter(Athlete.district.ilike(effective_district))
        ac_q = ac_q.filter(Academy.district.ilike(effective_district))
        ch_q = ch_q.filter(Coach.district.ilike(effective_district))
    if sport_id:
        ath_q = ath_q.filter(Athlete.sport_id == sport_id)

    athletes = ath_q.all()
    academies = ac_q.all()
    coaches = ch_q.all()

    verified_stages = {"Identity Verified", "Achievement Verified", "Fully Verified Athlete"}
    verified_athletes = sum(1 for a in athletes if a.verification_stage in verified_stages)
    female_athletes = sum(1 for a in athletes if a.gender.lower() == "female")
    rural_athletes = sum(1 for a in athletes if a.is_rural)
    urban_athletes = len(athletes) - rural_athletes

    sports_map = {s.id: s.name for s in db.query(Sport).all()}
    by_sport = Counter(sports_map.get(a.sport_id, "Unassigned") for a in athletes)
    by_district = Counter(a.district or "Unspecified" for a in athletes)
    by_state = Counter(a.state or "Unspecified" for a in athletes)

    # Gap Map: compare registered athletes per district vs verified coaches & facilities
    all_districts = set(by_district.keys()) | {a.district for a in academies if a.district} | {c.district for c in coaches if c.district}
    gap_map = []
    for dist in sorted(all_districts):
        if dist == "Unspecified":
            continue
        dist_ath = sum(1 for a in athletes if a.district == dist)
        dist_coach = sum(1 for c in coaches if c.district == dist)
        dist_acad = sum(1 for a in academies if a.district == dist)
        dist_fac = db.query(Facility).filter(Facility.district == dist).count()
        gaps = []
        if dist_coach == 0:
            gaps.append("No verified coaches registered")
        if dist_fac == 0:
            gaps.append("No registered facilities")
        if dist_acad == 0:
            gaps.append("No academy infrastructure")
        gap_map.append(
            {
                "district": dist,
                "athletes": dist_ath,
                "coaches": dist_coach,
                "academies": dist_acad,
                "facilities": dist_fac,
                "identified_gaps": gaps,
                "funding_data_status": "Demo CSR commitments tracked; official treasury disbursement feed unavailable",
            }
        )

    sponsorship_total = sum(
        s.amount_inr for s in db.query(Sponsorship).filter(Sponsorship.status.in_(["accepted", "completed"])).all()
    )
    scholarship_count = db.query(Scholarship).count()

    return {
        "jurisdiction": jurisdiction_note,
        "privacy_notice": "Aggregated statistics only. Confidential safety incidents and private wellness logs are strictly excluded.",
        "summary": {
            "registered_athletes": len(athletes),
            "verified_athletes": verified_athletes,
            "female_athletes": female_athletes,
            "rural_athletes": rural_athletes,
            "urban_athletes": urban_athletes,
            "academies_count": len(academies),
            "coaches_count": len(coaches),
            "scholarships_listed": scholarship_count,
            "demo_funding_committed_inr": sponsorship_total,
            "official_budget_utilization": "Unavailable (requires State Treasury API integration)",
        },
        "sport_participation": [{"sport": k, "count": v} for k, v in by_sport.items()],
        "district_participation": [{"district": k, "count": v} for k, v in by_district.items()],
        "state_participation": [{"state": k, "count": v} for k, v in by_state.items()],
        "gap_map": gap_map,
    }


@router.get("/analytics")
def get_government_analytics(
    state: Optional[str] = None,
    district: Optional[str] = None,
    sport_id: Optional[int] = None,
    current_user: User = Depends(require_roles("government", "admin")),
    db: Session = Depends(get_db),
):
    gov_profile = (
        db.query(GovernmentUser).filter(GovernmentUser.user_id == current_user.id).first()
        if current_user.role.name == "government"
        else None
    )
    return _compute_analytics(db, gov_profile, state, district, sport_id)


@router.get("/export")
def export_government_csv(
    state: Optional[str] = None,
    district: Optional[str] = None,
    current_user: User = Depends(require_roles("government", "admin")),
    db: Session = Depends(get_db),
):
    gov_profile = (
        db.query(GovernmentUser).filter(GovernmentUser.user_id == current_user.id).first()
        if current_user.role.name == "government"
        else None
    )
    data = _compute_analytics(db, gov_profile, state, district, None)

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["District", "Registered Athletes", "Coaches", "Academies", "Facilities", "Identified Gaps"])
    for row in data["gap_map"]:
        writer.writerow(
            [
                row["district"],
                row["athletes"],
                row["coaches"],
                row["academies"],
                row["facilities"],
                "; ".join(row["identified_gaps"]) or "None flagged in demo dataset",
            ]
        )
    log_audit(db, current_user.id, "government.export_csv", "analytics", "gap_map")
    db.commit()
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=athletix_gap_report.csv"},
    )
