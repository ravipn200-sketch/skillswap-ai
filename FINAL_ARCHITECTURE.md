# SkillSwap AI – Final System Architecture

## 1. High-Level Stack
- **Frontend:** React 19 + Vite 6 SPA (`frontend/`), Tailwind/CSS variables (`#F5F0E8`, `#173F3A`, `#E9A58D`, `#D9E8C5`), Framer Motion, Lucide React, Recharts, Axios (`apiClient.js`).
- **Backend:** FastAPI + Uvicorn ASGI (`backend/`), Motor async MongoDB driver (`motor>=3.6.0`), Pydantic v2, Argon2 (`pwdlib`), PyJWT (`HS256`), ReportLab + QRCode.
- **Database:** MongoDB Atlas (`skillswap_ai`) with 27+ collections and unique/compound indexes initialized on startup (`backend/app/core/database.py`).
- **Reverse Proxy / Staging:** Nginx (`frontend/nginx.conf`, `frontend/nginx.prod.conf`) serving static SPA assets with `try_files` fallback and proxying `/api/` to FastAPI (`backend:8000`).

## 2. Backend Module Layout
- `app/core/`: `config.py`, `database.py`, `security.py`, `csrf.py`, `rate_limiter.py`, `exceptions.py`.
- `app/routes/`: `auth.py`, `profile.py`, `dashboard.py`, `skills.py`, `courses.py`, `matching_routes.py`, `ai_routes.py`, `community_routes.py`, `mentorship_routes.py`, `messaging_routes.py`, `progress_routes.py`, `achievement_routes.py`, `certificate_routes.py`, `admin_routes.py`, `health.py`.
- `app/services/`: Business logic, `platform_settings_service.py`, `permission_service.py`, `audit_service.py`, `storage_service.py`, `certificate_pdf_service.py`.

## 3. Frontend Portal Structure
- **Public:** `/`, `/login`, `/register`, `/forgot-password`, `/reset-password`, `/verify/:verificationCode`.
- **Student & Instructor (`/dashboard/*`):** Overview, Explore Skills, Courses, Learning Player, Instructor Studio, Skill Exchange (Direct & Circular), AI Assistant, Roadmaps, Communities, Mentorship, Sessions, Messages, Notifications, Progress, Analytics, Achievements, Certificates.
- **Admin Portal (`/admin/*`):** Permission-gated RBAC layout (`AdminLayout` + `AdminSidebar`) covering Overview, Users, Skills, Courses, Communities, Reports, Mentorship, Exchanges, Certificates, AI Usage, Analytics, and Audit Logs.
