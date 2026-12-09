# API Documentation — ATHLETIX

**Base URL:** `http://127.0.0.1:8000/api/v1`  
**Interactive Docs:** `http://127.0.0.1:8000/docs` (Swagger UI) & `/redoc`  
**Auth Scheme:** `Authorization: Bearer <jwt_token>`

---

## 1. Authentication & Users (`/auth`, `/users`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register user with role (`athlete`, `parent`, `coach`, `academy`, `sponsor`, etc.) and create role profile |
| POST | `/auth/login` | Public | Authenticate user, create session, return JWT + user summary |
| POST | `/auth/logout` | Authenticated | Revoke current JWT session |
| POST | `/auth/password-reset/request` | Public | Generate password reset token (returned in dev/demo response & logged) |
| POST | `/auth/password-reset/confirm` | Public | Reset password with token |
| GET | `/auth/me` | Authenticated | Get current user & role profile |
| PUT | `/users/me` | Authenticated | Update user profile details |
| GET | `/users/admin/list` | `admin` | List all users, roles, account statuses |
| PATCH | `/users/admin/{user_id}/status` | `admin` | Activate/suspend user account |

## 2. Athletes & Digital Passport (`/athletes`, `/passports`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/athletes/me` | `athlete` | Full athlete dashboard data |
| PUT | `/athletes/me` | `athlete` | Update sport, location, age category, bio, career interests |
| GET | `/athletes/discover` | Authenticated | Search verified athletes (filtered by sport, state, district, verification) |
| POST | `/athletes/achievements` | `athlete` | Add achievement / competition record |
| POST | `/athletes/training` | `athlete`, `coach` | Log training record or coach training plan |
| GET | `/passports/me` | `athlete` | Get own Digital Athlete Passport + privacy toggles |
| PUT | `/passports/me/privacy` | `athlete` | Update public QR sharing toggles |
| GET | `/passports/public/{passport_code}` | Public | Public QR verification endpoint respecting privacy settings |

## 3. Verification & Documents (`/verifications`, `/documents`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/documents/upload` | Authenticated | Upload certificate, ID, credential, or training video |
| POST | `/verifications` | Authenticated | Submit verification request (identity, achievement, coach, academy, sponsor) |
| GET | `/verifications/mine` | Authenticated | View own verification requests & history |
| GET | `/verifications/queue` | `verification_officer`, `admin` | Review queue with AI checksum/duplicate flags |
| POST | `/verifications/{id}/review` | `verification_officer`, `admin` | Approve or reject with reason; updates entity verification stage |

## 4. Coaches, Academies & Facilities (`/coaches`, `/academies`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/coaches` | Authenticated | Search verified coaches |
| POST | `/coaches/connect/{coach_id}` | `athlete` | Request coach connection |
| PATCH | `/coaches/connections/{link_id}` | `coach` | Accept/reject athlete connection or add endorsement |
| POST | `/coaches/training-plans` | `coach` | Create training plan & feedback for connected athlete |
| GET | `/academies` | Authenticated | Search verified academies, facilities, and smart unused slots |
| POST | `/academies/facilities` | `academy` | Add facility or publish unused training slots |

## 5. Parent Connect (`/parents`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/parents/link-athlete` | `parent`, `athlete` | Link parent and athlete (enforces minor/adult consent) |
| GET | `/parents/overview` | `parent` | View authorized athlete profile, coach/academy, schedule, proposals |
| POST | `/parents/balance-plan` | `athlete`, `parent` | Add/update Education & Sports Balance Planner entries |
| GET | `/parents/balance-plan/{athlete_id}` | `athlete`, `parent` | Retrieve combined academic + training schedule |
| POST | `/parents/proposal` | `athlete` | Create *Convince with Confidence* structured proposal |
| POST | `/parents/communications` | `parent` | Send message or meeting request to coach |
| PATCH | `/parents/communications/{id}/reply` | `coach` | Coach replies to parent |
| POST | `/parents/assistant` | `parent`, `athlete` | Query grounded AI Parent Confidence Assistant |

## 6. Opportunities & Sponsors (`/opportunities`, `/sponsors`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/opportunities/scholarships` | Authenticated | List scholarships with source & last-updated metadata |
| POST | `/opportunities/scholarships/{id}/apply` | `athlete` | Track scholarship application |
| GET | `/opportunities/competitions` | Authenticated | List competitions & trials |
| POST | `/opportunities/competitions/{id}/register` | `athlete` | Register for competition/trial & track selection stage |
| GET | `/opportunities/matches` | `athlete` | Personalized opportunity matching |
| POST | `/sponsors/offers` | `sponsor` | Send sponsorship offer (demo commitment labeled clearly) |
| PATCH | `/sponsors/offers/{id}/respond` | `athlete` | Accept or decline sponsorship offer |
| PATCH | `/sponsors/offers/{id}/milestone` | `sponsor`, `athlete` | Update milestone progress & impact evidence |
| GET | `/sponsors/impact` | `sponsor` | Sponsor impact dashboard summary |

## 7. Women Athlete Safety (`/safety`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET/POST | `/safety/trusted-contacts` | Authenticated | Manage trusted contacts |
| POST | `/safety/journeys` | Authenticated | Start consent-based safe journey tracking |
| POST | `/safety/journeys/{id}/checkin` | Authenticated | Confirm safe check-in or mark missed check-in |
| POST | `/safety/sos` | Authenticated | Trigger **Simulated** Emergency SOS |
| POST | `/safety/incidents` | Authenticated | Submit confidential incident report |
| GET | `/safety/incidents/mine` | Authenticated | View own submitted reports |
| GET | `/safety/officer/dashboard` | `safety_officer` | Strictly restricted Safety Officer queue (incidents + active/missed journeys + SOS) |
| PATCH | `/safety/officer/incidents/{id}` | `safety_officer` | Update confidential incident status & officer follow-up notes |

## 8. Government, AI, Exchange, Wellness & Careers
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/government/analytics` | `government`, `admin` | Jurisdiction-scoped aggregated stats & Gap Map |
| GET | `/government/export` | `government`, `admin` | Authorized CSV/JSON aggregate export |
| POST | `/ai/analyze-video` | `athlete`, `coach` | Upload/analyze training video via OpenCV/MediaPipe |
| GET | `/ai/reports` | `athlete`, `coach` | List AI movement reports & session comparisons |
| GET/POST | `/resources` & `/resources/{id}/request` | Authenticated / `academy` | Sports Resource Exchange listings & requests |
| PATCH | `/resources/requests/{id}` | `academy`, `admin` | Approve/handover equipment |
| GET/POST | `/wellness/logs` | `athlete` | Private wellness check-ins (strictly athlete-only) |
| GET/POST | `/careers/pathways` & `/careers/mentorships` | Authenticated | Career transition pathways & former athlete mentorship |
| GET | `/notifications` | Authenticated | Notification centre |
