# Database Design — ATHLETIX

**Database Engine:** PostgreSQL 19  
**ORM / Migrations:** SQLAlchemy 2.x + Alembic

## 1. Entity-Relationship Overview

```mermaid
erDiagram
    roles ||--o{ users : assigns
    users ||--o| athletes : has_profile
    users ||--o| parents : has_profile
    users ||--o| coaches : has_profile
    users ||--o| academies : manages
    users ||--o| sponsors : represents
    users ||--o| government_users : represents
    users ||--o{ notifications : receives
    users ||--o{ audit_logs : performs
    users ||--o{ documents : uploads

    sports ||--o{ athletes : primary_sport
    sports ||--o{ competitions : categorizes
    sports ||--o{ training_records : tracks

    athletes ||--|| athlete_passports : owns
    athletes ||--o{ achievements : earns
    athletes ||--o{ training_records : logs
    athletes ||--o{ ai_reports : receives
    athletes ||--o{ wellness_records : tracks
    athletes ||--o{ trusted_contacts : designates
    athletes ||--o{ journey_sessions : starts
    athletes ||--o{ consent_records : grants

    parents ||--o{ parent_athlete_links : linked_to
    athletes ||--o{ parent_athlete_links : linked_with
    parents ||--o{ parent_communications : initiates
    coaches ||--o{ parent_communications : responds

    coaches ||--o{ coach_athlete_links : mentors
    athletes ||--o{ coach_athlete_links : mentored_by
    academies ||--o{ facilities : operates
    academies ||--o{ resources : lists
    sponsors ||--o{ sponsorships : funds
    athletes ||--o{ sponsorships : receives
```

## 2. Core Normalized Tables

1. **`roles`** (`id`, `name`, `description`) — Seeded with the 9 system roles.
2. **`users`** (`id`, `email`, `password_hash`, `full_name`, `phone`, `role_id`, `status`, `state`, `district`, `created_at`, `updated_at`)
3. **`password_reset_tokens`** (`id`, `user_id`, `token_hash`, `expires_at`, `used_at`)
4. **`user_sessions`** (`id`, `user_id`, `token_jti`, `expires_at`, `revoked_at`, `created_at`)
5. **`sports`** (`id`, `name`, `category`, `supports_ai_analysis`, `description`)
6. **`academies`** (`id`, `user_id`, `name`, `registration_number`, `state`, `district`, `address`, `is_rural`, `verification_status`, `safety_certified`, `facilities_summary`, `sports_offered`, `created_at`)
7. **`coaches`** (`id`, `user_id`, `academy_id`, `sport_id`, `credentials`, `certification_level`, `experience_years`, `bio`, `verification_status`, `state`, `district`, `created_at`)
8. **`athletes`** (`id`, `user_id`, `sport_id`, `coach_id`, `academy_id`, `date_of_birth`, `gender`, `age_category`, `state`, `district`, `is_rural`, `is_minor`, `guardian_consent_status`, `verification_stage`, `bio`, `career_interests`, `created_at`)
9. **`athlete_passports`** (`id`, `athlete_id`, `passport_code`, `qr_payload`, `share_achievements`, `share_certificates`, `share_competitions`, `share_endorsements`, `share_academy`, `share_location`, `share_training_progress`, `updated_at`)
10. **`parents`** (`id`, `user_id`, `occupation`, `preferred_language`, `state`, `district`, `created_at`)
11. **`parent_athlete_links`** (`id`, `parent_id`, `athlete_id`, `relationship_type`, `status`, `guardian_consent_given`, `shared_sections`, `created_at`)
12. **`sponsors`** (`id`, `user_id`, `organization_name`, `organization_type`, `registration_id`, `website`, `focus_sports`, `verification_status`, `state`, `district`, `created_at`)
13. **`government_users`** (`id`, `user_id`, `department`, `designation`, `jurisdiction_level`, `assigned_state`, `assigned_district`, `created_at`)
14. **`achievements`** (`id`, `athlete_id`, `title`, `event_name`, `level`, `medal_or_rank`, `achieved_date`, `verification_status`, `document_id`, `created_at`)
15. **`competitions`** (`id`, `title`, `sport_id`, `level`, `state`, `district`, `venue`, `start_date`, `end_date`, `registration_deadline`, `eligibility`, `is_trial`, `source_name`, `last_updated`, `created_at`)
16. **`competition_registrations`** (`id`, `competition_id`, `athlete_id`, `status`, `selection_stage`, `result_summary`, `created_at`)
17. **`training_records`** (`id`, `athlete_id`, `coach_id`, `sport_id`, `title`, `plan_details`, `duration_minutes`, `intensity`, `session_date`, `coach_feedback`, `milestone_tag`, `created_at`)
18. **`coach_athlete_links`** (`id`, `coach_id`, `athlete_id`, `status`, `endorsement_text`, `created_at`)
19. **`documents`** (`id`, `owner_user_id`, `document_type`, `original_filename`, `stored_filename`, `mime_type`, `file_size_bytes`, `sha256_checksum`, `created_at`)
20. **`verification_requests`** (`id`, `requester_user_id`, `target_type`, `target_id`, `document_id`, `status`, `reviewer_user_id`, `review_notes`, `ai_flag_status`, `ai_flag_reason`, `submitted_at`, `reviewed_at`)
21. **`scholarships`** (`id`, `title`, `provider_name`, `provider_type`, `sport_focus`, `eligibility`, `required_documents`, `amount_inr`, `deadline`, `source_url`, `last_updated`, `created_at`)
22. **`scholarship_applications`** (`id`, `scholarship_id`, `athlete_id`, `status`, `notes`, `submitted_at`)
23. **`sponsorships`** (`id`, `sponsor_id`, `athlete_id`, `academy_id`, `sponsorship_type`, `title`, `amount_inr`, `is_demo_commitment`, `status`, `milestones_json`, `impact_summary`, `created_at`, `updated_at`)
24. **`facilities`** (`id`, `academy_id`, `name`, `sport_id`, `capacity`, `safety_verified`, `unused_slots_json`, `district`, `state`, `created_at`)
25. **`resources`** (`id`, `academy_id`, `owner_user_id`, `title`, `category`, `condition`, `quantity`, `location`, `status`, `created_at`)
26. **`resource_requests`** (`id`, `resource_id`, `athlete_id`, `status`, `notes`, `handover_notes`, `created_at`, `updated_at`)
27. **`trusted_contacts`** (`id`, `user_id`, `name`, `relationship`, `phone`, `email`, `created_at`)
28. **`journey_sessions`** (`id`, `user_id`, `origin`, `destination`, `eta_minutes`, `check_in_interval_minutes`, `consent_location_shared`, `last_lat`, `last_lng`, `status`, `is_simulated`, `last_check_in_at`, `created_at`)
29. **`safety_incidents`** (`id`, `reporter_user_id`, `category`, `title`, `description`, `location`, `incident_date`, `is_anonymous`, `is_sos_simulated`, `status`, `assigned_officer_id`, `officer_notes`, `created_at`, `updated_at`)
30. **`parent_communications`** (`id`, `parent_id`, `coach_id`, `athlete_id`, `message_type`, `subject`, `message`, `proposed_meeting_at`, `coach_reply`, `status`, `created_at`)
31. **`ai_reports`** (`id`, `athlete_id`, `sport_key`, `video_document_id`, `analysis_mode`, `metrics_json`, `strengths_json`, `improvements_json`, `practice_goals_json`, `limitations_note`, `created_at`)
32. **`wellness_records`** (`id`, `athlete_id`, `record_date`, `training_hours`, `sleep_hours`, `fatigue_score`, `rest_notes`, `created_at`)
33. **`notifications`** (`id`, `user_id`, `title`, `message`, `category`, `is_read`, `link_path`, `created_at`)
34. **`consent_records`** (`id`, `athlete_id`, `subject_user_id`, `consent_scope`, `granted`, `updated_at`)
35. **`audit_logs`** (`id`, `actor_user_id`, `action`, `entity_type`, `entity_id`, `details_json`, `created_at`)
36. **`balance_plans` & `mentorships`** — Supporting Education & Sports Balance Planner entries and Former Athlete Mentorship requests.

## 3. Indexing & Constraints
- Foreign keys with explicit `ON DELETE CASCADE` or `ON DELETE SET NULL`.
- Unique constraints on `users.email`, `roles.name`, `athlete_passports.passport_code`, and composite uniqueness on `(parent_id, athlete_id)`.
- Indexes on `users(role_id, state, district)`, `athletes(sport_id, state, district, verification_stage)`, `verification_requests(status)`, `safety_incidents(status, reporter_user_id)`, `notifications(user_id, is_read)`.
