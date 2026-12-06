from uuid import UUID, uuid4
import pytest

from app.core.config import get_settings
from app.core.database import db_manager
from app.core.exceptions import AppException
from app.services.storage_service import generate_safe_object_key, validate_upload_content


async def _reg_login(async_client, email: str, name: str, isolated_test_db=None, role: str = None):
    res = await async_client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!", "confirm_password": "Password123!"},
    )
    assert res.status_code == 201
    uid = res.json()["data"]["user"]["id"]
    if role and isolated_test_db is not None:
        await isolated_test_db.users.update_one({"_id": UUID(uid)}, {"$set": {"role": role}})
    async_client.cookies.clear()
    login = await async_client.post("/api/v1/auth/login", json={"email": email, "password": "Password123!"})
    assert login.status_code == 200
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    return login.json()["data"]["user"], {"X-CSRF-Token": csrf}, dict(login.cookies)


async def test_e2e_student_instructor_admin_certificate_journey(async_client, isolated_test_db):
    # 1. Provision super_admin, instructor, and student
    _, h_sup, c_sup = await _reg_login(async_client, "e2e_sup@test.com", "E2E SuperAdmin", isolated_test_db, "super_admin")
    inst, h_ins, c_ins = await _reg_login(async_client, "e2e_ins@test.com", "E2E Instructor", isolated_test_db, "instructor")
    stu, h_stu, c_stu = await _reg_login(async_client, "e2e_stu@test.com", "E2E Student")

    # 2. Student updates profile & checks dashboard
    prof_res = await async_client.put(
        "/api/v1/profile",
        json={"country": "India", "biography": "E2E Learner"},
        cookies=c_stu,
        headers=h_stu,
    )
    assert prof_res.status_code == 200
    dash = await async_client.get("/api/v1/dashboard/overview", cookies=c_stu, headers=h_stu)
    assert dash.status_code == 200

    # 3. Student submits custom skill -> SuperAdmin approves it
    sk_res = await async_client.post(
        "/api/v1/skills/custom",
        json={"name": "TypeScript Architecture", "category": "Technology", "description": "Type-safe apps"},
        cookies=c_stu,
        headers=h_stu,
    )
    assert sk_res.status_code in (200, 201)
    sk_data = sk_res.json()["data"]
    skill_id = sk_data.get("id") or sk_data.get("skill_id")

    app_sk = await async_client.post(
        f"/api/v1/admin/skills/{skill_id}/approve",
        json={"verified": True},
        cookies=c_sup,
        headers=h_sup,
    )
    assert app_sk.status_code == 200

    # 4. Instructor creates course -> SuperAdmin publishes -> Student enrolls & completes
    course_res = await async_client.post(
        "/api/v1/courses",
        json={
            "title": "TypeScript Bootcamp",
            "skill_id": skill_id,
            "category": "Technology",
            "difficulty": "Beginner",
            "short_description": "Learn TypeScript fundamentals end to end.",
            "full_description": "A comprehensive hands-on course covering TypeScript types, generics, and architecture.",
            "sections": [
                {
                    "section_id": "sec1",
                    "title": "Core",
                    "lessons": [{"lesson_id": "les1", "title": "Types", "content_type": "text", "text_content": "Intro to types"}],
                }
            ],
        },
        cookies=c_ins,
        headers=h_ins,
    )
    assert course_res.status_code == 201
    c_data = course_res.json()["data"]
    course_id = c_data.get("id") or c_data.get("course_id") or c_data["course"]["id"]

    app_c = await async_client.post(
        f"/api/v1/admin/courses/{course_id}/approve",
        json={"reason": "Ready for learners"},
        cookies=c_sup,
        headers=h_sup,
    )
    assert app_c.status_code == 200

    enr = await async_client.post(f"/api/v1/courses/{course_id}/enroll", cookies=c_stu, headers=h_stu)
    assert enr.status_code in (200, 201)

    comp = await async_client.post("/api/v1/lessons/les1/complete", json={"course_id": course_id}, cookies=c_stu, headers=h_stu)
    assert comp.status_code == 200

    # 5. Student claims certificate, downloads PDF, public verifies, admin revokes
    cert_res = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "course_completion", "entity_id": course_id},
        cookies=c_stu,
        headers=h_stu,
    )
    assert cert_res.status_code == 201
    cert = cert_res.json()["data"]

    pdf_res = await async_client.get(f"/api/v1/certificates/{cert['certificate_id']}/download", cookies=c_stu, headers=h_stu)
    assert pdf_res.status_code == 200
    assert pdf_res.content.startswith(b"%PDF-")

    pub = await async_client.get(f"/api/v1/certificates/verify/{cert['verification_code']}")
    assert pub.status_code == 200
    assert pub.json()["data"]["valid"] is True

    rev = await async_client.post(
        f"/api/v1/admin/certificates/{cert['certificate_id']}/revoke",
        json={"reason": "E2E revocation check"},
        cookies=c_sup,
        headers=h_sup,
    )
    assert rev.status_code == 200

    pub_after = await async_client.get(f"/api/v1/certificates/verify/{cert['verification_code']}")
    assert pub_after.json()["data"]["valid"] is False
    assert pub_after.json()["data"]["status"] == "revoked"

    # 6. Audit logs captured all admin actions
    aud = await async_client.get("/api/v1/admin/audit-logs", cookies=c_sup, headers=h_sup)
    assert aud.status_code == 200
    actions = {a["action"] for a in aud.json()["data"]}
    assert "skill_approved" in actions
    assert "course_approved" in actions
    assert "certificate_revoked" in actions


async def test_e2e_persistent_ai_settings_health_probes_and_storage_security(async_client, isolated_test_db):
    _, h_sup, c_sup = await _reg_login(async_client, "e2e_cfg@test.com", "Cfg SuperAdmin", isolated_test_db, "super_admin")

    # Persistent AI config in platform_settings
    upd = await async_client.patch(
        "/api/v1/admin/ai-usage/config",
        json={"daily_message_limit": 120},
        cookies=c_sup,
        headers=h_sup,
    )
    assert upd.status_code == 200
    assert upd.json()["data"]["daily_message_limit"] == 120

    persisted_doc = await isolated_test_db.platform_settings.find_one({"setting_key": "ai_config"})
    assert persisted_doc is not None
    assert persisted_doc["ai_daily_message_limit"] == 120

    ai_status = await async_client.get("/api/v1/ai/status", cookies=c_sup, headers=h_sup)
    assert ai_status.status_code == 200
    assert ai_status.json()["data"]["daily_limit"] == 120

    # Health liveness & readiness
    live = await async_client.get("/api/v1/health/live")
    assert live.status_code == 200
    assert live.json()["data"]["status"] == "alive"

    # In isolated_test_db mode, SQLAlchemy engine IS connected -> readiness returns 200
    ready = await async_client.get("/api/v1/health/ready")
    assert ready.status_code == 200
    assert ready.json()["data"]["database"] == "connected"

    # Storage validation security
    assert validate_upload_content("cert.pdf", b"%PDF-1.4\n...", ("application/pdf",)) == "application/pdf"
    with pytest.raises(AppException):
        validate_upload_content("evil.png", b"<script>alert(1)</script>", ("image/png",))
    with pytest.raises(AppException):
        validate_upload_content("malware.exe", b"MZ...", ("application/pdf",))

    safe_key = generate_safe_object_key("../user1", "assignments/..", ".pdf")
    assert ".." not in safe_key
