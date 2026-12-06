# SkillSwap AI – Pre-Launch Release Checklist

- [x] Backend unit + E2E integration tests passing against `InMemoryDB` (84/84 passed).
- [x] Frontend production Vite build passing with zero chunk-size warnings.
- [x] Docker Compose build (`backend` + `frontend` Nginx) verified locally.
- [x] Liveness (`/api/v1/health/live`) and readiness (`/api/v1/health/ready`) endpoints verified.
- [x] Persistent `platform_settings` for AI daily limits verified.
- [x] Legal & policy draft templates prepared (`docs/LEGAL_AND_POLICY_DRAFTS.md`).
- [ ] **Blocker:** Whitelist deployment/staging IP in MongoDB Atlas Network Access and verify `GET /api/v1/health/ready` returns `200 OK` + live Atlas CRUD/index persistence.
- [ ] **Pending:** Configure live `AI_API_KEY` and S3-compatible object storage credentials (`S3_*`).
- [ ] **Pending:** Execute full browser E2E walkthrough against live staging with Atlas connected.
- [ ] **Pending:** Provision production `super_admin` via `scripts/provision_admin.py` and configure production domain + HTTPS.
