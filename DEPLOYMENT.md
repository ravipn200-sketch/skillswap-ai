# SkillSwap AI – Production Deployment, Backup & Recovery Guide

## 1. Prerequisites & Environment Variables
- Copy `backend/.env.production.example` to `backend/.env` (or inject via your secret manager).
- **Never** expose `JWT_SECRET_KEY`, `MONGODB_URI`, `SMTP_PASSWORD`, or `AI_API_KEY` in `frontend/.env` (`VITE_*` variables are bundled into client JS).
- Set `APP_ENV=production` and `COOKIE_SECURE=true` behind HTTPS.

## 2. MongoDB Atlas Network & TLS Checklist
- Add your deployment server's static outbound IPv4/CIDR (or VPC Peering / PrivateLink) to **MongoDB Atlas → Network Access → IP Access List**.
- Never use `0.0.0.0/0` permanently in production.
- Verify readiness via `GET /api/v1/health/ready` (`200 OK` only when Atlas ping succeeds; `503` otherwise).
- Indexes are initialized automatically on FastAPI startup via `ensure_indexes(db)` in `backend/app/core/database.py`.

## 3. Super Administrator Provisioning
Run on the backend container/host:
```bash
python -m scripts.provision_admin admin@yourdomain.com "Platform Admin" "StrongPassword!123"
```

## 4. Docker Compose Local / Staging Run
```bash
docker compose up --build -d
```
- Frontend Nginx serves the React SPA with `try_files $uri $uri/ /index.html;` so `/dashboard/*`, `/admin/*`, and `/verify/:verificationCode` work on full page refresh.

## 5. Backup & Recovery Procedure
### MongoDB Atlas Backups
1. Enable **Atlas Continuous Cloud Backup** (or scheduled snapshots every 6–24 hours) on your production cluster.
2. For logical exports before major migrations:
   ```bash
   mongodump --uri="$MONGODB_URI" --db="$DATABASE_NAME" --archive="skillswap_backup_$(date +%F).gz" --gzip
   ```
3. To restore into a clean database:
   ```bash
   mongorestore --uri="$MONGODB_URI" --nsFrom="$DATABASE_NAME.*" --nsTo="${DATABASE_NAME}_restored.*" --archive="skillswap_backup_YYYY-MM-DD.gz" --gzip
   ```

### Certificate Verification Continuity
- Verification codes (`certificates.verification_code`) and issuance snapshots (`recipient_name_snapshot`, `entity_title_snapshot`) are stored directly in `certificates`. Restoring `certificates` and `certificate_audit_logs` preserves all QR verification URLs (`/verify/:verificationCode`) even if user profiles change later.

### Secret Recovery
- Rotate `JWT_SECRET_KEY`, `AI_API_KEY`, and MongoDB credentials immediately in your secret manager if compromised; rotating `JWT_SECRET_KEY` invalidates all active sessions cleanly.
