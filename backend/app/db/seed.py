"""Idempotent database seed script for ATHLETIX with fictional demo accounts across all 9 roles."""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    Academy,
    Achievement,
    Athlete,
    AthletePassport,
    BalancePlanEntry,
    CareerPathway,
    Coach,
    CoachAthleteLink,
    Competition,
    CompetitionRegistration,
    ConvinceProposal,
    Facility,
    GovernmentUser,
    JourneySession,
    Mentorship,
    Notification,
    Parent,
    ParentAthleteLink,
    ParentCommunication,
    ResourceListing,
    Role,
    SafetyIncident,
    Scholarship,
    Sponsor,
    Sponsorship,
    Sport,
    TrainingRecord,
    TrustedContact,
    User,
    VerificationRequest,
    WellnessRecord,
)

DEMO_PASSWORD = "DemoUser@2026"

ROLE_DEFINITIONS = [
    ("athlete", "Athlete", "Registered sports athlete with Digital Athlete Passport"),
    ("parent", "Parent / Guardian", "Parent or legal guardian connected with consent"),
    ("coach", "Coach", "Verified sports coach managing plans and feedback"),
    ("academy", "Sports Academy", "Sports academy managing facilities, trials, and equipment"),
    ("sponsor", "Sponsor", "Verified corporate/CSR or institutional sponsor"),
    ("government", "Government Authority", "State/district sports authority viewing aggregated stats"),
    ("safety_officer", "Women Athlete Safety Officer", "Authorized safety officer handling confidential incidents and SOS"),
    ("verification_officer", "Verification Officer", "Authorized reviewer for identities, certificates, and credentials"),
    ("admin", "Platform Administrator", "System administrator managing accounts and audit logs"),
]

SPORTS_DATA = [
    ("Athletics (Sprint & Track)", "Track & Field", True, "100m, 200m, 400m sprints, hurdles, and relay running mechanics."),
    ("Badminton", "Racquet Sports", False, "Singles and doubles footwork, agility, and smash biomechanics."),
    ("Wrestling", "Combat Sports", False, "Freestyle and Greco-Roman mat strength and balance."),
    ("Archery", "Precision Sports", False, "Recurve and compound target consistency and posture."),
    ("Football", "Team Sports", False, "Midfield endurance, sprint bursts, and tactical passing."),
    ("Weightlifting", "Strength Sports", True, "Snatch, clean & jerk, and squat stability mechanics."),
    ("Boxing", "Combat Sports", False, "Footwork, guard posture, and ring endurance."),
]


def seed_database(db: Session) -> None:
    """Populate roles, sports, fictional demo users, and connected ecosystem records if empty."""
    roles_by_name: dict[str, Role] = {}
    for name, display_name, desc in ROLE_DEFINITIONS:
        role = db.query(Role).filter(Role.name == name).first()
        if not role:
            role = Role(name=name, display_name=display_name, description=desc)
            db.add(role)
            db.flush()
        roles_by_name[name] = role

    sports_by_name: dict[str, Sport] = {}
    for name, category, ai_supported, desc in SPORTS_DATA:
        sport = db.query(Sport).filter(Sport.name == name).first()
        if not sport:
            sport = Sport(name=name, category=category, supports_ai_analysis=ai_supported, description=desc)
            db.add(sport)
            db.flush()
        sports_by_name[name] = sport

    if db.query(User).count() > 0:
        db.commit()
        return

    pwd_hash = hash_password(DEMO_PASSWORD)

    def make_user(email: str, name: str, role_key: str, state: str, district: str, phone: str) -> User:
        u = User(
            email=email,
            password_hash=pwd_hash,
            full_name=name,
            phone=phone,
            role_id=roles_by_name[role_key].id,
            status="active",
            state=state,
            district=district,
        )
        db.add(u)
        db.flush()
        return u

    # Fictional demo accounts for all 9 roles
    u_athlete = make_user("ananya.demo@athletix.in", "Ananya Deshmukh", "athlete", "Maharashtra", "Satara", "+91-98000-10001")
    u_athlete2 = make_user("rohan.demo@athletix.in", "Rohan Kumar", "athlete", "Haryana", "Jhajjar", "+91-98000-10002")
    u_athlete3 = make_user("meera.demo@athletix.in", "Meera Devi", "athlete", "Manipur", "Imphal West", "+91-98000-10003")
    u_parent = make_user("sunita.parent@athletix.in", "Sunita Deshmukh", "parent", "Maharashtra", "Satara", "+91-98000-20001")
    u_coach = make_user("vikram.coach@athletix.in", "Coach Vikram Rathore", "coach", "Maharashtra", "Pune", "+91-98000-30001")
    u_academy = make_user("sahyadri.academy@athletix.in", "Sahyadri Athletics Foundation", "academy", "Maharashtra", "Pune", "+91-98000-40001")
    u_sponsor = make_user("csr.sponsor@athletix.in", "Kiran Infra Foundation (Demo CSR)", "sponsor", "Maharashtra", "Mumbai", "+91-98000-50001")
    u_gov = make_user("director.gov@athletix.in", "Rajesh Kulkarni (State Sports Officer)", "government", "Maharashtra", "", "+91-98000-60001")
    u_safety = make_user("kavita.safety@athletix.in", "Kavita Nair (Safety Officer)", "safety_officer", "Maharashtra", "Pune", "+91-98000-70001")
    u_verif = make_user("arjun.verify@athletix.in", "Arjun Mehta (Verification Officer)", "verification_officer", "Maharashtra", "Pune", "+91-98000-80001")
    u_admin = make_user("admin@athletix.in", "Platform Administrator", "admin", "Delhi", "New Delhi", "+91-98000-90001")

    # Academy & Facilities
    academy = Academy(
        user_id=u_academy.id,
        name="Sahyadri Athletics & Track Academy",
        registration_number="MH-ACAD-2021-409",
        state="Maharashtra",
        district="Pune",
        address="Balewadi Sports Corridor, Pune, Maharashtra",
        is_rural=False,
        verification_status="Academy Verified",
        safety_certified=True,
        safety_notes="24x7 female warden at hostel, CCTV-monitored track entry, verified transport shuttles.",
        facilities_summary="400m synthetic 8-lane track, strength biomechanics lab, girls residential wing.",
        sports_offered=["Athletics (Sprint & Track)", "Weightlifting"],
        equipment_available="Starting blocks, timing gates, hurdles, sprint spikes bank",
    )
    db.add(academy)
    db.flush()

    db.add(
        Facility(
            academy_id=academy.id,
            name="Balewadi Annex 400m Synthetic Track",
            sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
            capacity=45,
            safety_verified=True,
            unused_slots_json=[
                {"day": "Tuesday", "slot": "14:00 - 16:00", "open_spots": 12, "fee": "Free for verified rural athletes"},
                {"day": "Thursday", "slot": "14:30 - 16:30", "open_spots": 10, "fee": "Free for verified rural athletes"},
            ],
            state="Maharashtra",
            district="Pune",
        )
    )

    # Coach
    coach = Coach(
        user_id=u_coach.id,
        academy_id=academy.id,
        sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
        credentials="NIS Patiala Diploma in Athletics; World Athletics Level 2 Sprint Coach",
        certification_level="NIS Certified Level 2",
        experience_years=11,
        bio="Specializes in U-19 & Senior sprint acceleration, rural talent scouting, and injury-safe periodization.",
        verification_status="Coach Verified",
        state="Maharashtra",
        district="Pune",
    )
    db.add(coach)
    db.flush()

    # Athletes & Passports
    ath1 = Athlete(
        user_id=u_athlete.id,
        sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
        coach_id=coach.id,
        academy_id=academy.id,
        date_of_birth=date(2008, 5, 14),
        gender="Female",
        age_category="U-19 Junior",
        state="Maharashtra",
        district="Satara",
        is_rural=True,
        is_minor=False,
        guardian_consent_status="granted",
        verification_stage="Fully Verified Athlete",
        bio="100m & 200m sprinter from Satara rural cluster aiming for National Junior Athletics podium.",
        milestones_json=[
            {"title": "District 100m Gold (12.18s)", "completed": True, "date": "2026-02-15"},
            {"title": "Sub-12.00s Sprint Block Transition", "completed": False, "date": "2026-12-30"},
        ],
        career_interests=["Sports Science", "Coaching"],
    )
    ath2 = Athlete(
        user_id=u_athlete2.id,
        sport_id=sports_by_name["Wrestling"].id,
        date_of_birth=date(2007, 9, 3),
        gender="Male",
        age_category="U-20",
        state="Haryana",
        district="Jhajjar",
        is_rural=True,
        is_minor=False,
        guardian_consent_status="not_required",
        verification_stage="Achievement Verified",
        bio="65kg Freestyle wrestler training at village akhara seeking certified coaching and travel grants.",
        milestones_json=[{"title": "State Freestyle Semifinalist", "completed": True, "date": "2026-04-10"}],
        career_interests=["Fitness Training", "Mentorship"],
    )
    ath3 = Athlete(
        user_id=u_athlete3.id,
        sport_id=sports_by_name["Weightlifting"].id,
        date_of_birth=date(2010, 2, 21),
        gender="Female",
        age_category="U-17 Youth",
        state="Manipur",
        district="Imphal West",
        is_rural=False,
        is_minor=True,
        guardian_consent_status="pending",
        verification_stage="Identity Verified",
        bio="49kg youth weightlifter focusing on snatch technical symmetry.",
        milestones_json=[{"title": "Youth District Clean & Jerk PB", "completed": True, "date": "2026-06-02"}],
        career_interests=["Sports Administration"],
    )
    db.add_all([ath1, ath2, ath3])
    db.flush()

    db.add_all([
        AthletePassport(athlete_id=ath1.id, passport_code="ATH-IND-MH-0001", share_training_progress=True),
        AthletePassport(athlete_id=ath2.id, passport_code="ATH-IND-HR-0002"),
        AthletePassport(athlete_id=ath3.id, passport_code="ATH-IND-MN-0003"),
    ])

    db.add(
        CoachAthleteLink(
            coach_id=coach.id,
            athlete_id=ath1.id,
            status="active",
            endorsement_text="Consistent 12.1s sprinter with disciplined recovery habits and high academic attendance.",
        )
    )

    db.add_all([
        Achievement(
            athlete_id=ath1.id,
            title="100m Sprint Gold Medal",
            event_name="Maharashtra State Junior Athletics Meet",
            level="State",
            medal_or_rank="Gold (12.14s)",
            achieved_date=date(2026, 8, 19),
            verification_status="Approved",
        ),
        Achievement(
            athlete_id=ath1.id,
            title="200m Sprint Silver Medal",
            event_name="Western Zone Junior Athletics Championship",
            level="Zonal",
            medal_or_rank="Silver (25.02s)",
            achieved_date=date(2026, 10, 4),
            verification_status="Approved",
        ),
        Achievement(
            athlete_id=ath2.id,
            title="65kg Freestyle Bronze",
            event_name="Haryana State Wrestling Trials",
            level="State",
            medal_or_rank="Bronze",
            achieved_date=date(2026, 7, 12),
            verification_status="Approved",
        ),
    ])

    db.add_all([
        TrainingRecord(
            athlete_id=ath1.id,
            coach_id=coach.id,
            sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
            title="Block Start & First 30m Acceleration",
            plan_details="6x30m block starts with 3-min full recovery + hip drive sled pulls (15kg).",
            duration_minutes=75,
            intensity="High",
            session_date=date.today() - timedelta(days=2),
            coach_feedback="Drive phase shin angle improved; maintain relaxed shoulders past 20m.",
            milestone_tag="Acceleration Phase",
            completed=True,
        ),
        TrainingRecord(
            athlete_id=ath1.id,
            coach_id=coach.id,
            sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
            title="Tempo Endurance & Mobility",
            plan_details="8x150m at 75% effort + hamstring eccentric control.",
            duration_minutes=60,
            intensity="Moderate",
            session_date=date.today() + timedelta(days=1),
            coach_feedback="Scheduled session",
            milestone_tag="Speed Endurance",
            completed=False,
        ),
    ])

    # Parent Connect
    parent = Parent(
        user_id=u_parent.id,
        occupation="School Teacher",
        preferred_language="Marathi / English",
        state="Maharashtra",
        district="Satara",
    )
    db.add(parent)
    db.flush()

    db.add(
        ParentAthleteLink(
            parent_id=parent.id,
            athlete_id=ath1.id,
            relationship_type="Mother",
            status="active",
            guardian_consent_given=True,
        )
    )
    db.add_all([
        BalancePlanEntry(athlete_id=ath1.id, day_of_week="Monday", category="training", title="Morning Track Sprint Drills", time_slot="06:00 - 07:30", hours=2, notes="Coach Vikram supervised"),
        BalancePlanEntry(athlete_id=ath1.id, day_of_week="Monday", category="academic", title="Class 12 Science Lectures", time_slot="09:00 - 15:00", hours=6, notes="Full attendance maintained"),
        BalancePlanEntry(athlete_id=ath1.id, day_of_week="Monday", category="study", title="Physics & Biology Revision", time_slot="18:30 - 20:30", hours=2, notes="Board exam preparation"),
        BalancePlanEntry(athlete_id=ath1.id, day_of_week="Wednesday", category="rest", title="Active Recovery & Sleep Check", time_slot="21:30 - 06:00", hours=8, notes="Mandatory 8h rest"),
    ])
    db.add(
        ConvinceProposal(
            athlete_id=ath1.id,
            title="2026-27 Academic & Sprint Development Plan",
            education_plan="Maintain 85%+ Class 12 attendance with morning-only track sessions and evening study block.",
            estimated_monthly_expense_inr=4500,
            scholarship_options="Khelo India Athlete Support & State Sports Merit Scholarship (eligible upon state podium).",
            safety_arrangements="Registered Sahyadri Academy with verified female warden and tracked shuttle.",
            alternative_careers="B.Sc. Sports Science, NIS Certified Coaching, Sports Physiotherapy, or Sports Management.",
            athlete_note="Maa, this plan keeps my board exams first while letting me train safely for Nationals.",
            parent_response="Appreciated the clear schedule and safety verification from Coach Vikram.",
            status="reviewed",
        )
    )
    db.add(
        ParentCommunication(
            parent_id=parent.id,
            coach_id=coach.id,
            athlete_id=ath1.id,
            message_type="meeting_request",
            subject="Board Exam Month Training Load Adjustment",
            message="Namaste Coach, can Ananya reduce evening track days during February prelim exams?",
            proposed_meeting_at="Saturday 11:00 AM",
            coach_reply="Of course. We already shift to morning-only maintenance sessions during exam weeks.",
            status="replied",
        )
    )

    # Scholarships & Competitions
    db.add_all([
        Scholarship(
            title="National Youth Track & Field Merit Grant (Reference Scheme)",
            provider_name="Ministry / National Sports Support Portal (Reference)",
            provider_type="government",
            sport_focus="Athletics (Sprint & Track)",
            eligibility="Verified state medalists under age 21 with active academy enrollment.",
            required_documents=["Aadhaar/ID Proof", "State Medal Certificate", "Academy Enrollment Letter"],
            amount_inr=120000,
            deadline=date.today() + timedelta(days=45),
            source_name="National Sports Authority Bulletin (Demo Grounded Reference)",
            source_url="https://sportsauthorityofindia.nic.in/",
            last_updated=date.today() - timedelta(days=3),
        ),
        Scholarship(
            title="Women Grassroots Equipment & Travel Stipend",
            provider_name="Kiran Infra CSR Sports Initiative (Demo)",
            provider_type="csr",
            sport_focus="All Sports",
            eligibility="Female athletes from rural or tier-2/3 districts with Identity Verified status.",
            required_documents=["Identity Verification", "Coach Recommendation"],
            amount_inr=45000,
            deadline=date.today() + timedelta(days=30),
            source_name="ATHLETIX Partner CSR Registry",
            source_url="",
            last_updated=date.today() - timedelta(days=1),
        ),
    ])

    comp1 = Competition(
        title="National Junior Athletics Selection Trials 2026",
        sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
        level="National",
        state="Maharashtra",
        district="Pune",
        venue="Shiv Chhatrapati Sports Complex, Balewadi",
        start_date=date.today() + timedelta(days=25),
        end_date=date.today() + timedelta(days=28),
        registration_deadline=date.today() + timedelta(days=15),
        eligibility="U-19 verified athletes meeting state qualifying timing (100m <= 12.60s).",
        is_trial=True,
        source_name="State Athletics Federation Circular (Demo Reference)",
        last_updated=date.today() - timedelta(days=2),
    )
    comp2 = Competition(
        title="Satara District Open Track & Rural Talent Meet",
        sport_id=sports_by_name["Athletics (Sprint & Track)"].id,
        level="District",
        state="Maharashtra",
        district="Satara",
        venue="Chhatrapati Shahu Stadium, Satara",
        start_date=date.today() + timedelta(days=12),
        end_date=date.today() + timedelta(days=13),
        registration_deadline=date.today() + timedelta(days=7),
        eligibility="Open to Satara district U-17, U-19, and Senior athletes.",
        is_trial=False,
        source_name="District Sports Office Satara",
        last_updated=date.today() - timedelta(days=1),
    )
    db.add_all([comp1, comp2])
    db.flush()

    db.add(
        CompetitionRegistration(
            competition_id=comp1.id,
            athlete_id=ath1.id,
            status="shortlisted",
            selection_stage="Document & Timing Verified",
            result_summary="Qualified for Heat 2 Trials",
        )
    )

    # Sponsor & Sponsorship
    sponsor = Sponsor(
        user_id=u_sponsor.id,
        organization_name="Kiran Infra Foundation (Demo CSR)",
        organization_type="Corporate CSR",
        registration_id="CSR-MH-2023-8812",
        website="https://example.org/kiran-csr",
        focus_sports=["Athletics (Sprint & Track)", "Wrestling", "Weightlifting"],
        verification_status="Verified Sponsor",
        state="Maharashtra",
        district="Mumbai",
    )
    db.add(sponsor)
    db.flush()

    db.add(
        Sponsorship(
            sponsor_id=sponsor.id,
            athlete_id=ath1.id,
            sponsorship_type="equipment",
            title="Sprint Spikes, Nutrition & National Trial Travel Support (Demo)",
            description="Demo CSR commitment covering competition spikes and Pune-to-Delhi trial travel.",
            amount_inr=35000,
            is_demo_commitment=True,
            status="accepted",
            milestones_json=[
                {"title": "Sprint Spikes & Kit Delivered", "status": "completed", "evidence": "Invoice #DEMO-01 uploaded"},
                {"title": "National Trial Participation", "status": "in_progress", "evidence": "Pending competition attendance"},
            ],
            impact_summary="1 verified rural female sprinter equipped for state-to-national transition.",
        )
    )

    # Government User
    db.add(
        GovernmentUser(
            user_id=u_gov.id,
            department="Directorate of Sports & Youth Services, Maharashtra",
            designation="Joint Director (Talent & Infrastructure)",
            jurisdiction_level="state",
            assigned_state="Maharashtra",
            assigned_district="",
        )
    )

    # Verification Requests
    db.add_all([
        VerificationRequest(
            requester_user_id=u_athlete2.id,
            target_type="athlete_identity",
            target_id=ath2.id,
            title="Rohan Kumar — Aadhaar & Domicile Identity Review",
            status="pending",
            ai_flag_status="clear",
        ),
        VerificationRequest(
            requester_user_id=u_athlete3.id,
            target_type="certificate",
            target_id=ath3.id,
            title="Meera Devi — Youth Weightlifting State Certificate",
            status="pending",
            ai_flag_status="flagged_for_review",
            ai_flag_reason="Demo flag: Document resolution below 150 DPI — human officer visual check advised.",
        ),
    ])

    # Safety Module Demo Data (strictly isolated to safety_officer + owner)
    db.add(
        TrustedContact(
            user_id=u_athlete.id,
            name="Sunita Deshmukh",
            relationship_label="Mother",
            phone="+91-98000-20001",
            email="sunita.parent@athletix.in",
        )
    )
    db.add(
        JourneySession(
            user_id=u_athlete.id,
            origin="Sahyadri Academy Hostel",
            destination="Balewadi Synthetic Track",
            eta_minutes=20,
            check_in_interval_minutes=15,
            consent_location_shared=True,
            last_lat=18.5793,
            last_lng=73.7654,
            status="checked_in_safe",
            is_simulated=True,
        )
    )
    db.add(
        SafetyIncident(
            reporter_user_id=u_athlete.id,
            category="Unsafe transport",
            title="Poor lighting near evening shuttle pickup gate (Demo Report)",
            description="Gate 3 outside practice arena lacks street lighting after 6:45 PM.",
            location="Balewadi Outer Ring Gate 3, Pune",
            incident_date=date.today() - timedelta(days=4),
            is_anonymous=False,
            is_sos_simulated=False,
            status="under_review",
            assigned_officer_id=u_safety.id,
            officer_notes="Coordinating with facility safety warden to add LED floodlights.",
        )
    )

    # Resource Exchange
    db.add_all([
        ResourceListing(
            academy_id=academy.id,
            owner_user_id=u_academy.id,
            title="Track Sprint Spikes (UK Size 7 & 8)",
            category="Shoes",
            condition="Gently Used",
            quantity=4,
            location="Pune, Maharashtra",
            status="available",
        ),
        ResourceListing(
            academy_id=academy.id,
            owner_user_id=u_academy.id,
            title="Training Hurdles & Agility Cones Kit",
            category="Training Equipment",
            condition="Good",
            quantity=2,
            location="Pune, Maharashtra",
            status="available",
        ),
    ])

    # Wellness Logs (strictly athlete-private)
    db.add_all([
        WellnessRecord(
            athlete_id=ath1.id,
            record_date=date.today() - timedelta(days=2),
            training_hours=2.0,
            sleep_hours=8.0,
            fatigue_score=4,
            rest_notes="Good recovery after morning sprint blocks.",
        ),
        WellnessRecord(
            athlete_id=ath1.id,
            record_date=date.today() - timedelta(days=1),
            training_hours=1.5,
            sleep_hours=7.5,
            fatigue_score=3,
            rest_notes="Light hamstring stretch and hydration.",
        ),
    ])

    # Career Pathways & Mentorships
    db.add_all([
        CareerPathway(
            title="NIS Certified Athletics & Grassroots Coach",
            track="Coaching",
            summary="Transition from competitive athletics into certified district, academy, or SAI coaching roles.",
            learning_resources=["NSNIS Patiala Diploma Syllabus", "World Athletics Level 1 & 2 CECS"],
            certifications=["NSNIS Certificate Course in Sports Coaching", "First Aid & Athlete Safeguarding"],
        ),
        CareerPathway(
            title="Sports Science & Performance Analytics",
            track="Sports Science",
            summary="Apply biomechanics, strength conditioning, and recovery monitoring to support athletes.",
            learning_resources=["Foundations of Sports Biomechanics", "Load Management & Injury Prevention"],
            certifications=["B.Sc./M.Sc. Sports Science", "CSCS / ASCA Level 1"],
        ),
        CareerPathway(
            title="Sports Administration & Event Operations",
            track="Sports Administration",
            summary="Lead federation governance, tournament operations, athlete welfare, and CSR partnerships.",
            learning_resources=["National Sports Governance Primer", "Tournament Logistics & Safe Sport"],
            certifications=["PG Diploma in Sports Management"],
        ),
    ])

    db.add(
        Mentorship(
            mentor_name="Prakash Pawar (Former National 400m Medalist)",
            mentor_background="12 years national athletics circuit; currently mentors rural sprinters transitioning into coaching.",
            sport="Athletics (Sprint & Track)",
            topic="Balancing Board Exams & National Trials",
            status="open",
        )
    )

    # Notifications
    db.add_all([
        Notification(
            user_id=u_athlete.id,
            title="Digital Athlete Passport Active",
            message="Your passport ATH-IND-MH-0001 is verified and ready for QR sharing.",
            category="verification",
            link_path="/dashboard",
        ),
        Notification(
            user_id=u_verif.id,
            title="2 Verification Requests Pending Review",
            message="Identity and certificate submissions await officer verification.",
            category="verification",
            link_path="/dashboard",
        ),
    ])

    db.commit()


if __name__ == "__main__":
    with SessionLocal() as session:
        seed_database(session)
        print("ATHLETIX demo database seeded successfully.")
