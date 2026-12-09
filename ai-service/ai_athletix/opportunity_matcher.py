"""Explainable opportunity matching engine for athletes."""

from typing import Any, Dict, List


def rank_opportunities_for_athlete(
    athlete_sport: str,
    athlete_state: str,
    athlete_district: str,
    verification_stage: str,
    scholarships: List[Dict[str, Any]],
    competitions: List[Dict[str, Any]],
    coaches: List[Dict[str, Any]],
    academies: List[Dict[str, Any]],
) -> Dict[str, List[Dict[str, Any]]]:
    """Score and explain recommended opportunities using transparent rule matching."""
    is_verified = verification_stage in {
        "Identity Verified",
        "Achievement Verified",
        "Fully Verified Athlete",
    }

    matched_scholarships = []
    for s in scholarships:
        score = 50
        reasons = []
        if s.get("sport_focus") in ("All Sports", athlete_sport):
            score += 30
            reasons.append(f"Matches sport ({s.get('sport_focus')})")
        if is_verified:
            score += 20
            reasons.append("Profile meets baseline verification check")
        matched_scholarships.append({**s, "match_score": min(100, score), "match_reasons": reasons})

    matched_competitions = []
    for c in competitions:
        score = 40
        reasons = []
        if c.get("sport_name") == athlete_sport:
            score += 35
            reasons.append(f"Matches primary sport ({athlete_sport})")
        if c.get("state") == athlete_state:
            score += 15
            reasons.append(f"In your state ({athlete_state})")
        if c.get("district") and c.get("district") == athlete_district:
            score += 10
            reasons.append(f"Local district event ({athlete_district})")
        matched_competitions.append({**c, "match_score": min(100, score), "match_reasons": reasons})

    matched_coaches = []
    for ch in coaches:
        score = 40
        reasons = []
        if ch.get("sport_name") == athlete_sport:
            score += 35
            reasons.append(f"Specializes in {athlete_sport}")
        if ch.get("verification_status") == "Coach Verified":
            score += 15
            reasons.append("Verified credentials")
        if ch.get("state") == athlete_state:
            score += 10
            reasons.append(f"Located in {athlete_state}")
        matched_coaches.append({**ch, "match_score": min(100, score), "match_reasons": reasons})

    matched_academies = []
    for ac in academies:
        score = 40
        reasons = []
        if athlete_sport in (ac.get("sports_offered") or []):
            score += 35
            reasons.append(f"Offers {athlete_sport}")
        if ac.get("safety_certified"):
            score += 15
            reasons.append("Safety certified facility")
        if ac.get("state") == athlete_state:
            score += 10
            reasons.append(f"State match ({athlete_state})")
        matched_academies.append({**ac, "match_score": min(100, score), "match_reasons": reasons})

    return {
        "scholarships": sorted(matched_scholarships, key=lambda x: x["match_score"], reverse=True),
        "competitions": sorted(matched_competitions, key=lambda x: x["match_score"], reverse=True),
        "coaches": sorted(matched_coaches, key=lambda x: x["match_score"], reverse=True),
        "academies": sorted(matched_academies, key=lambda x: x["match_score"], reverse=True),
    }
