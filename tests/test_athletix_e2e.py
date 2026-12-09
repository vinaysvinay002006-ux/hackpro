"""Comprehensive automated integration, RBAC security, CV AI, and 15-workflow E2E tests for ATHLETIX."""

import sys
import uuid
from pathlib import Path

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402

client = TestClient(app)


def login_token(email: str, password: str = "DemoUser@2026") -> dict[str, str]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_rbac_strict_isolation_safety_and_wellness():
    """Verify confidential safety incidents and private wellness logs reject unauthorized roles with 403."""
    coach_hdr = login_token("vikram.coach@athletix.in")
    sponsor_hdr = login_token("csr.sponsor@athletix.in")
    gov_hdr = login_token("director.gov@athletix.in")
    safety_hdr = login_token("kavita.safety@athletix.in")

    for hdr in (coach_hdr, sponsor_hdr, gov_hdr):
        assert client.get("/api/v1/safety/officer/dashboard", headers=hdr).status_code == 403
        assert client.get("/api/v1/wellness/logs", headers=hdr).status_code == 403

    assert client.get("/api/v1/safety/officer/dashboard", headers=safety_hdr).status_code == 200


def test_digital_passport_public_qr_and_privacy_controls():
    """Verify QR PNG generation and athlete-controlled privacy toggles on public passport."""
    ath_hdr = login_token("ananya.demo@athletix.in")

    # Hide achievements publicly
    r = client.put(
        "/api/v1/passports/me/privacy",
        headers=ath_hdr,
        json={
            "share_achievements": False,
            "share_certificates": True,
            "share_competitions": True,
            "share_endorsements": True,
            "share_academy": True,
            "share_location": True,
            "share_training_progress": False,
        },
    )
    assert r.status_code == 200

    pub = client.get("/api/v1/passports/public/ATH-IND-MH-0001")
    assert pub.status_code == 200
    assert pub.json()["achievements"] == []

    # Restore achievements sharing
    r2 = client.put(
        "/api/v1/passports/me/privacy",
        headers=ath_hdr,
        json={
            "share_achievements": True,
            "share_certificates": True,
            "share_competitions": True,
            "share_endorsements": True,
            "share_academy": True,
            "share_location": True,
            "share_training_progress": True,
        },
    )
    assert r2.status_code == 200
    pub2 = client.get("/api/v1/passports/public/ATH-IND-MH-0001")
    assert len(pub2.json()["achievements"]) >= 1

    qr = client.get("/api/v1/passports/public/ATH-IND-MH-0001/qr")
    assert qr.status_code == 200
    assert qr.headers["content-type"] == "image/png"


def test_ai_video_analysis_pipeline(tmp_path: Path):
    """Generate a real synthetic sprint motion clip and run OpenCV/MediaPipe analyzer through API."""
    video_path = tmp_path / "sprint_test.avi"
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    out = cv2.VideoWriter(str(video_path), fourcc, 15.0, (320, 180))
    for idx in range(24):
        frame = np.zeros((180, 320, 3), dtype=np.uint8)
        x_pos = 40 + idx * 8
        cv2.rectangle(frame, (x_pos, 50), (x_pos + 30, 140), (255, 255, 255), -1)
        out.write(frame)
    out.release()

    ath_hdr = login_token("ananya.demo@athletix.in")
    with open(video_path, "rb") as f:
        res = client.post(
            "/api/v1/ai/analyze-video",
            headers=ath_hdr,
            data={"sport_key": "sprint_stride"},
            files={"file": ("sprint_test.avi", f, "video/x-msvideo")},
        )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["metrics"]["frames_analyzed"] > 0
    assert "left_right_symmetry_pct" in body["metrics"]
    assert body["limitations_note"]


def test_complete_15_connected_workflows():
    """Execute all 15 end-to-end ecosystem workflows connected in PostgreSQL."""
    unique_tag = uuid.uuid4().hex[:6]
    ath_email = f"e2e.athlete.{unique_tag}@athletix.in"

    # 1. Athlete registers and creates profile
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": ath_email,
            "password": "TestPassword@123",
            "full_name": f"E2E Athlete {unique_tag}",
            "phone": "+91-90000-11111",
            "role": "athlete",
            "state": "Maharashtra",
            "district": "Kolhapur",
            "sport_id": 1,
            "gender": "Female",
            "age_category": "U-19 Junior",
            "is_rural": True,
        },
    )
    assert reg.status_code == 201, reg.text
    ath_hdr = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    ath_me = client.get("/api/v1/athletes/me", headers=ath_hdr).json()
    ath_id = ath_me["id"]

    # 2. Athlete submits certificate for verification
    doc_up = client.post(
        "/api/v1/documents/upload",
        headers=ath_hdr,
        data={"document_type": "certificate"},
        files={"file": ("cert.txt", b"District 100m Gold Certificate E2E", "text/plain")},
    )
    assert doc_up.status_code == 201, doc_up.text
    doc_id = doc_up.json()["document_id"]

    ver_sub = client.post(
        "/api/v1/verifications",
        headers=ath_hdr,
        json={"target_type": "athlete_identity", "target_id": ath_id, "title": f"ID Review {unique_tag}", "document_id": doc_id},
    )
    assert ver_sub.status_code == 201
    ver_id = ver_sub.json()["id"]

    # 3. Verification officer approves the profile
    ver_hdr = login_token("arjun.verify@athletix.in")
    rev = client.post(
        f"/api/v1/verifications/{ver_id}/review",
        headers=ver_hdr,
        json={"decision": "approved", "review_notes": "Approved in E2E workflow"},
    )
    assert rev.status_code == 200
    assert client.get("/api/v1/athletes/me", headers=ath_hdr).json()["verification_stage"] == "Identity Verified"

    # 4. Athlete connects with a coach & coach approves
    coaches = client.get("/api/v1/coaches", headers=ath_hdr).json()["coaches"]
    coach_id = coaches[0]["id"]
    conn = client.post(f"/api/v1/coaches/connect/{coach_id}", headers=ath_hdr)
    assert conn.status_code == 201
    link_id = conn.json()["link_id"]

    coach_hdr = login_token("vikram.coach@athletix.in")
    app_link = client.patch(
        f"/api/v1/coaches/connections/{link_id}?status_value=active&endorsement_text=Promising+sprinter",
        headers=coach_hdr,
    )
    assert app_link.status_code == 200

    # 5. Coach creates a training plan
    plan = client.post(
        "/api/v1/athletes/training",
        headers=coach_hdr,
        json={
            "athlete_id": ath_id,
            "title": "Acceleration Mechanics Block",
            "plan_details": "4x30m starts",
            "duration_minutes": 60,
            "intensity": "High",
        },
    )
    assert plan.status_code == 201
    rec_id = plan.json()["id"]

    # 6. Athlete tracks development
    tog = client.patch(f"/api/v1/athletes/training/{rec_id}/complete", headers=ath_hdr)
    assert tog.status_code == 200 and tog.json()["completed"] is True

    # 7. Athlete discovers competitions and scholarships
    matches = client.get("/api/v1/opportunities/matches", headers=ath_hdr)
    assert matches.status_code == 200
    sch_id = matches.json()["scholarships"][0]["id"]
    comp_id = matches.json()["competitions"][0]["id"]
    assert client.post(f"/api/v1/opportunities/scholarships/{sch_id}/apply", headers=ath_hdr).status_code == 201
    assert client.post(f"/api/v1/opportunities/competitions/{comp_id}/register", headers=ath_hdr).status_code == 201

    # 8. Athlete invites a parent
    inv = client.post(
        "/api/v1/parents/link-athlete",
        headers=ath_hdr,
        json={"athlete_email": "sunita.parent@athletix.in", "relationship_type": "Mother", "guardian_consent_given": True},
    )
    assert inv.status_code == 201

    # 9. Parent views authorized info and communicates with coach
    par_hdr = login_token("sunita.parent@athletix.in")
    par_ov = client.get("/api/v1/parents/overview", headers=par_hdr)
    assert par_ov.status_code == 200
    assert any(a["athlete_id"] == ath_id and a["authorized"] for a in par_ov.json()["linked_athletes"])
    comm = client.post(
        "/api/v1/parents/communications",
        headers=par_hdr,
        json={"athlete_id": ath_id, "subject": "Schedule Check", "message": "Confirm morning timing please"},
    )
    assert comm.status_code == 201

    # 10. Sponsor discovers verified athlete and sends an offer
    sp_hdr = login_token("csr.sponsor@athletix.in")
    offer = client.post(
        "/api/v1/sponsors/offers",
        headers=sp_hdr,
        json={"athlete_id": ath_id, "sponsorship_type": "equipment", "title": "E2E Spikes Grant", "amount_inr": 15000},
    )
    assert offer.status_code == 201
    offer_id = offer.json()["id"]

    # 11. Athlete accepts offer
    acc = client.patch(f"/api/v1/sponsors/offers/{offer_id}/respond?decision=accepted", headers=ath_hdr)
    assert acc.status_code == 200 and acc.json()["status"] == "accepted"

    # 12. Sponsor tracks support milestones
    ms = client.patch(
        f"/api/v1/sponsors/offers/{offer_id}/milestone?milestone_index=1&status_value=completed&evidence=Delivered",
        headers=sp_hdr,
    )
    assert ms.status_code == 200

    # 13. Athlete starts safety journey & shares location with consent
    j = client.post(
        "/api/v1/safety/journeys",
        headers=ath_hdr,
        json={"origin": "Hostel", "destination": "Track", "eta_minutes": 20, "consent_location_shared": True, "last_lat": 16.7, "last_lng": 74.2},
    )
    assert j.status_code == 201
    assert client.post(f"/api/v1/safety/journeys/{j.json()['id']}/checkin?action=safe", headers=ath_hdr).status_code == 200

    # 14. Government dashboard displays aggregated statistics
    gov_hdr = login_token("director.gov@athletix.in")
    gov = client.get("/api/v1/government/analytics", headers=gov_hdr)
    assert gov.status_code == 200
    assert gov.json()["summary"]["registered_athletes"] >= 2

    # 15. Academy lists equipment in resource exchange & athlete requests it
    acad_hdr = login_token("sahyadri.academy@athletix.in")
    res_create = client.post(
        "/api/v1/resources",
        headers=acad_hdr,
        json={"title": f"Running Shoes {unique_tag}", "category": "Shoes", "condition": "New", "quantity": 2, "location": "Pune"},
    )
    assert res_create.status_code == 201
    res_id = res_create.json()["id"]
    req_create = client.post(f"/api/v1/resources/{res_id}/request", headers=ath_hdr)
    assert req_create.status_code == 201
    req_id = req_create.json()["id"]
    handover = client.patch(f"/api/v1/resources/requests/{req_id}?status_value=handed_over", headers=acad_hdr)
    assert handover.status_code == 200 and handover.json()["status"] == "handed_over"
