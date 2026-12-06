# SkillSwap AI – Production Deployment Guide

## 1. Recommended Student-Team Hosting Architecture
- **Frontend:** Vercel, Netlify, Cloudflare Pages, or Nginx static hosting (`frontend/dist`).
- **Backend:** Render, Railway, Fly.io, or a small VPS running Docker Compose (`render.yaml` included).
- **Database:** MongoDB Atlas (M0/M2/M10 with Network Access IP/VPC peering).
- **Object Storage:** Cloudflare R2 or AWS S3 (`S3_*` env vars in `backend/.env.production.example`).

## 2. Environment Configuration
1. Copy `backend/.env.production.example` to `backend/.env` (or configure secrets in your PaaS dashboard).
2. Set `APP_ENV=production`, `COOKIE_SECURE=true`, strong 64+ char `JWT_SECRET_KEY`, and exact `CORS_ORIGINS` / `FRONTEND_URL` (`https://<YOUR_DOMAIN>`).
3. Configure `VITE_API_BASE_URL` at frontend build time (e.g. `/api/v1` behind Nginx, or `https://api.<YOUR_DOMAIN>/api/v1`).

## 3. HTTPS & Reverse Proxy
- Use `frontend/nginx.prod.conf` when self-hosting behind Nginx + Let's Encrypt (`<YOUR_DOMAIN>` placeholder).
- Ensure SPA fallback (`try_files $uri $uri/ /index.html;`) is active so `/dashboard/*`, `/admin/*`, and `/verify/*` work on browser refresh.

## 4. Docker Staging / Production Run
```powershell
cd C:\Ravi\skillswapper\skillswap-ai
docker compose up -d --build
docker compose exec backend python -m scripts.provision_admin admin@yourdomain.com "Platform Admin" "StrongPassword!123"
```

## 5. Rollback & Backup
- Enable **MongoDB Atlas Continuous Cloud Backup** or scheduled `mongodump` snapshots (see `DEPLOYMENT.md`).
- Rollback by redeploying the previous container image tag (`docker compose up -d`) and restoring the matching Atlas snapshot if schema/data rollback is needed.
