# SkillSwap AI – Known Limitations

1. **Live MongoDB Atlas Network Access (Critical until unblocked):** The current host's dynamic ISP IP (`152.57.41.47`) is not whitelisted in Atlas Network Access, causing `[SSL: TLSV1_ALERT_INTERNAL_ERROR]` at the TLS handshake. Live Atlas CRUD and persistence-after-restart could not be executed until the IP is whitelisted.
2. **AI Provider Credentials Unconfigured (High):** `AI_API_KEY` is not set in `backend/.env`; AI generation endpoints return `503 Service Unavailable` until configured.
3. **Browser E2E & Live Staging Walkthrough (High):** Live browser automation against the running Docker stack with connected Atlas has not yet been executed.
4. **Managed Object Storage (Medium):** `S3StorageProvider` is implemented in `backend/app/services/storage_service.py` but unconfigured (`is_storage_configured: False`) until `S3_BUCKET`, `S3_ACCESS_KEY_ID`, and `S3_SECRET_ACCESS_KEY` are supplied.
5. **Private Messaging Real-Time Transport (Low):** `MessagesPage.jsx` uses a 6-second REST polling interval rather than WebSockets.
6. **Test Suite Deprecation Warnings (Low):** Pytest emits 79 third-party/test-helper deprecation warnings (`opentelemetry._logs`, Starlette `HTTP_422_UNPROCESSABLE_ENTITY`, `httpx` per-request `cookies=`).
