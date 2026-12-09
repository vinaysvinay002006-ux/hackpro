# Software Requirements Specification (SRS)
## ATHLETIX — National Athlete Opportunity, Intelligence & Development Network

**Version:** 1.0  
**Tagline:** *Every Talent Deserves a Chance. Every Athlete Deserves a Future.*

---

## 1. Introduction

### 1.1 Purpose
ATHLETIX is a unified national digital ecosystem designed to discover, develop, support, protect, and connect athletes across India. It addresses systemic barriers including financial constraints, lack of verified coaching and infrastructure, parental hesitation, limited opportunity discovery, and athlete safety concerns.

### 1.2 Scope & Stakeholder Roles
The platform supports **9 distinct backend-enforced user roles**:

1. **Athlete (`athlete`)** — Manages profile, Digital Athlete Passport (with QR public verification & granular privacy controls), training records, AI video analysis, wellness logs, safety journeys, scholarships/competitions, sponsorship offers, and parent invitations.
2. **Parent / Guardian (`parent`)** — Reviews consent-authorized athlete data, communicates with coaches, uses the Education & Sports Balance Planner, AI Parent Confidence Assistant, and *Convince with Confidence* proposals.
3. **Coach (`coach`)** — Manages credentials, connects with athletes, creates training plans, logs feedback, responds to parent meeting requests, and endorses athletes.
4. **Sports Academy (`academy`)** — Publishes verified registration, facilities, coaching staff, trials, smart facility unused slots, and lists equipment in the Sports Resource Exchange.
5. **Sponsor (`sponsor`)** — Undergoes organization verification, discovers verified athletes/academies/events, sends sponsorship offers, and tracks milestone-based impact.
6. **Government Authority (`government`)** — Views aggregated participation, infrastructure, scholarship, and funding analytics within assigned jurisdiction, explores the Sports Development Gap Map, and exports authorized reports (no access to confidential safety reports or private wellness logs).
7. **Women Athlete Safety Officer (`safety_officer`)** — Exclusively accesses confidential safety incident reports, active/missed SOS & safe journey alerts, and manages follow-up resolution.
8. **Verification Officer (`verification_officer`)** — Reviews athlete identities, certificates, achievements, coach credentials, academy registrations, and sponsor organizations; approves/rejects with reasons and reviews AI duplicate/suspicion flags.
9. **Platform Administrator (`admin`)** — Manages platform users, account statuses, audit logs, system health, and global configuration.

---

## 2. Functional Requirements

### FR-1: Authentication & Authorization
- Email + password registration and login with PBKDF2/Argon2/bcrypt secure password hashing.
- JWT access tokens + session tracking + password reset token workflow.
- Strict backend RBAC via FastAPI dependency guards (`require_roles(...)`) and resource ownership/consent checks.
- Account statuses (`active`, `pending`, `suspended`, `deactivated`).

### FR-2: Athlete Profile & Digital Athlete Passport
- Athlete profile: sport, state, district, rural/urban classification, age category, training records, achievements, competition history, coach/academy links, scholarships, sponsorships, milestones.
- **Digital Athlete Passport**: Unique passport code (`ATH-IND-...`), QR code generation, public verification endpoint `/api/v1/passports/public/{passport_code}` and `/passport/{passport_code}` frontend route.
- **Granular Privacy Controls**: Athlete toggles visibility of competition history, certificates, coach endorsements, academy affiliation, district, and training progress on the public passport.

### FR-3: AI Athlete Intelligence
- Video upload (`mp4`, `webm`, `mov`, `avi`) with modular sport analyzer architecture (`ai-service/`).
- Initial supported movement: **Athletics Sprint Start / Running Stride & Squat Jump Biomechanics** using OpenCV + MediaPipe Pose landmark detection (with transparent fallback/baseline frame-kinematic analysis when MediaPipe model weights or GPU/codec are unavailable, explicitly labeled with limitations).
- Outputs explainable metrics: stride symmetry, knee/hip/elbow joint angles, posture alignment, stability index, session-over-session comparison, strengths, improvement areas, and practice goals (supporting coaches, never replacing them).

### FR-4: Authenticity & Verification Workflow
- Submission for Athlete Identity, Certificates, Achievements, Coach Credentials, Academy Registrations, and Sponsor Organizations.
- Multi-stage verification statuses: `Profile Created` → `Identity Verified` → `Achievement Verified` / `Coach Verified` / `Academy Verified` → `Fully Verified Athlete`.
- Officer review queue with Approve / Reject + reason, resubmission flow, full audit history, and automated duplicate/checksum suspicion flagging (for human review only—never automatic fraud accusation).

### FR-5: Women Athlete Safety Module
- **Simulated Emergency SOS** (clearly labeled as simulated for demonstration—no real emergency dispatch).
- Trusted contacts management.
- Consent-based location sharing & **Safe Journey Tracking** (origin, destination, ETA, check-in interval, check-in action, missed check-in escalation).
- Confidential incident reporting (`Harassment`, `Discrimination`, `Unsafe transport`, `Unsafe accommodation`, `Coach misconduct`, `Academy misconduct`, `Bullying`, `Other safety concerns`).
- Strict isolation: Safety reports are accessible **only** to the reporting user (own submissions) and `safety_officer` (plus `admin` metadata audit if needed, never sponsors/coaches/gov).

### FR-6: Parent Connect
- Parent-athlete relationship linking with guardian consent for minors and granular sharing controls for adult athletes.
- **AI Parent Confidence Assistant**: Grounded Q&A on sports careers, academics, scholarships, expenses, alternative careers, and academy verification (never guarantees professional careers).
- **Education & Sports Balance Planner**: Weekly combined academic + training + competition + rest/recovery schedule.
- **Convince with Confidence**: Structured proposal builder generated by athlete for parent review.
- Parent-coach messaging & meeting requests.

### FR-7: Sponsor Ecosystem & Impact Tracker
- Sponsor organization verification, athlete/academy/event discovery, offer creation (`individual`, `team`, `academy`, `tournament`, `equipment`, `travel`, `training`), athlete acceptance/decline, milestone tracking with evidence, and clearly labeled demo funding impact summaries (never claiming real payment processing).

### FR-8: Government Authority Dashboard & Gap Map
- Aggregated state/district/sport/gender/rural-urban metrics, infrastructure & scholarship distribution, **Sports Development Gap Map** highlighting underserved districts with unavailable data clearly marked.
- Jurisdiction scoping (state/district assigned to the government user) and CSV/JSON authorized report export.

### FR-9: Coach, Academy, Hub, Resource Exchange, Wellness & Career Transition
- Coach training plans, feedback, endorsements; Academy facilities, trials, smart unused facility slots.
- Scholarship & Competition Hub with source, last-updated timestamps, and eligibility/application tracking (no fabricated official scheme submissions).
- Sports Resource Exchange (list gear/equipment, request, approve, handover, status tracking).
- Private Health & Wellness logs (sleep, training hours, fatigue, recovery reminders—explicitly non-diagnostic).
- Career Transition pathways, learning resources, and former-athlete mentorship connections.

---

## 3. Non-Functional Requirements
- **Security**: Password hashing, JWT bearer auth, CORS restrictions, role & ownership authorization on every endpoint, input validation via Pydantic v2, audit logging, no hardcoded secrets.
- **Usability & UI**: Deep navy surfaces (`#070D19`, `#0D1628`), electric blue primary (`#3B82F6`), teal secondary (`#14B8A6`), responsive layout across desktop and mobile.
- **Reliability**: Normalized PostgreSQL relational schema, transactional writes, structured error responses, automated pytest + browser verification.
