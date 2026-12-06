# SkillSwap AI – Security Checklist

- [x] Argon2 password hashing (`pwdlib[argon2]`), never storing plaintext passwords.
- [x] JWT (`HS256`, `sub`, `exp`, `jti`) in HttpOnly cookies with `revoked_tokens` and `tokens_valid_after` session invalidation.
- [x] Double-submit CSRF protection (`verify_csrf_if_cookie_auth`) on state-changing routes.
- [x] Sliding-window rate limiting on login, password recovery, custom skills, courses, matching, community posts, messaging, and certificate verification.
- [x] Backend-enforced RBAC (`require_admin_access`, `require_permission`) with `super_admin` protection and last-super-admin safeguards.
- [x] Production startup guard rejecting default `JWT_SECRET_KEY` and disabling `/docs` & `/redoc` when `APP_ENV=production`.
- [x] Magic-byte file validation and executable extension blocking in `storage_service.py`.
- [x] Public certificate verification (`/verify/:verificationCode`) excludes email, phone, and private user history.
- [x] `AI_API_KEY` and `MONGODB_URI` never exposed in API responses, Vite client bundles, or structured HTTP logs.
- [ ] **Owner Action Pending:** Restrict MongoDB Atlas Network Access to production/staging static IPs (or VPC peering).
- [ ] **Owner Action Pending:** Set production `JWT_SECRET_KEY`, `COOKIE_SECURE=true`, and HTTPS TLS certificates (`nginx.prod.conf`).
