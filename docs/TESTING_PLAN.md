# Testing Plan — ATHLETIX

## 1. Testing Strategy
1. **Unit & Service Tests (`pytest`)**: Password hashing, JWT lifecycle, verification status transitions, AI video fallback/landmark parser, parent consent rules, and safety isolation guards.
2. **API & RBAC Integration Tests (`pytest` + `TestClient`)**: Verify every protected endpoint against all 9 roles—explicitly asserting `401`/`403` for unauthorized roles (e.g., sponsors/coaches/government trying to access `/safety/officer/dashboard` or `/wellness/logs`).
3. **End-to-End Connected Workflow Verification**:
   - All 15 demonstration workflows from Section 24 of the specification executed against the live FastAPI + PostgreSQL backend.
4. **Frontend Build & Browser Verification**:
   - TypeScript typechecking (`tsc --noEmit`), Vite production build (`npm run build`), and real browser inspection of landing page, login flows, role dashboards, QR passport page, safety module, and responsive mobile viewports.

## 2. Critical Security Test Cases
- Safety incident report submitted by an athlete is invisible to `coach`, `sponsor`, `government`, and `academy`, and visible only to the reporter and `safety_officer`.
- Athlete wellness logs return `403` for any user other than the owning athlete.
- Government user assigned to a specific state/district only receives statistics within that jurisdiction.
- Minor athlete cannot share data with unverified parent without guardian consent.
