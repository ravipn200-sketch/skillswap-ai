# SkillSwap AI – Draft Legal & Policy Documents (For Owner Review)

> **NOTICE:** These are initial draft templates for review by the project owner and legal counsel prior to public publication. They do not constitute legal advice or certify regulatory compliance.

## 1. Privacy Policy (Draft)
- **Data Collected:** Account registration details (`full_name`, `email`, Argon2 password hash), onboarding preferences, learning activity, course progress, community posts, mentorship requests, and certificate issuance snapshots.
- **Cookies & Auth:** HttpOnly authentication cookie (`skillswap_access_token`) and CSRF cookie (`skillswap_csrf`).
- **Public Certificate Verification:** `/verify/:verificationCode` displays only recipient name snapshot, program title, issue date, certificate ID, and validity/revocation status — never email, phone, or private learning history.

## 2. Terms of Service (Draft)
- **Platform Purpose:** Peer-to-peer skill exchange, community learning, and course marketplace.
- **Certificates:** Platform-issued completion certificates verify completion of platform requirements only and are **not** accredited academic degrees.

## 3. Community Guidelines & Acceptable Use Policy (Draft)
- Respectful, constructive academic and peer-mentorship conduct across all categories.
- Harassment, spam, impersonation, unauthorized scraping, or sharing malicious executables/links is prohibited.
- Violating content may be reported via `ReportContentModal` and reviewed by authorized moderators.

## 4. Account Deletion Guidance
- Users may request account deletion or deactivation; administrative deletion sets `account_status="deleted"` and invalidates active JWT sessions (`tokens_valid_after`).

## 5. Certificate Verification Guidance
- Anyone with a verification URL (`/verify/:verificationCode`) or QR code can confirm whether a certificate is `issued` (valid) or `revoked` (invalid).
