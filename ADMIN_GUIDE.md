# SkillSwap AI – Administrator & Moderator Guide

## 1. Provisioning a Super Administrator
Run on the backend server or inside the running backend container:
```bash
python -m scripts.provision_admin admin@yourdomain.com "Platform Admin" "StrongPassword!123"
```

## 2. Role Hierarchy & Permissions
- **Moderator:** Overview, Users (read), Skill Review, Course Review, Community Moderation, Reports Review, Analytics (read).
- **Admin:** Moderator permissions + User Suspend/Restore, Session Revocation, Certificate Revocation, Mentorship & Exchange Oversight, AI Usage Read, Audit Logs Read.
- **Super Admin:** Admin permissions + Role Assignment (`PATCH /api/v1/admin/users/{id}/role`) and AI Daily Limit Configuration (`PATCH /api/v1/admin/ai-usage/config`).

## 3. Core Workflows (`/admin`)
- **Users (`/admin/users`):** Search/filter users; suspend or restore accounts with a mandatory audit reason. Suspending immediately invalidates active JWT sessions.
- **Skills & Courses (`/admin/skills`, `/admin/courses`):** Approve or reject pending submissions with documented reasons.
- **Reports (`/admin/moderation`):** Assign pending reports (`under_review`) and resolve with explicit actions (`none`, `remove_content`, `warn_user`, `restrict_user`, `suspend_user`).
- **Certificates (`/admin/certificates`):** Verify credentials or revoke compromised certificates (reflected immediately on `/verify/:verificationCode`).
- **Audit Logs (`/admin/audit-logs`):** Read-only, append-only accountability trail of all administrative actions.
