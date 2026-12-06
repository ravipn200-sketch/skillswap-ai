from uuid import UUID, uuid4
from app.core.config import get_settings


async def _register_and_login(async_client, email: str, name: str):
    res = await async_client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!", "confirm_password": "Password123!"},
    )
    assert res.status_code in (200, 201)
    async_client.cookies.clear()
    login = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    data = login.json()["data"]
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    return data["user"], headers, dict(login.cookies)


async def test_course_certificate_eligibility_duplicate_pdf_and_public_verify(async_client, isolated_test_db):
    user_a, headers_a, cookies_a = await _register_and_login(async_client, "cert_a@test.com", "Priya Sharma")
    user_b, headers_b, cookies_b = await _register_and_login(async_client, "cert_b@test.com", "Other User")

    skill_id = uuid4()
    await isolated_test_db.skills.insert_one({"_id": skill_id, "name": "Data Analysis", "normalized_name": "data_analysis"})
    course_id = uuid4()
    await isolated_test_db.courses.insert_one(
        {
            "_id": course_id,
            "title": "Applied Data Analysis",
            "instructor_id": UUID(user_b["id"]),
            "skill_id": skill_id,
            "status": "published",
            "is_published": True,
            "sections": [
                {
                    "section_id": "s1",
                    "title": "Module 1",
                    "lessons": [
                        {"lesson_id": "l1", "title": "Lesson 1"},
                        {"lesson_id": "l2", "title": "Lesson 2"},
                    ],
                }
            ],
        }
    )

    # Not enrolled -> rejected
    not_enr = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "course_completion", "entity_id": str(course_id)},
        cookies=cookies_a,
        headers=headers_a,
    )
    assert not_enr.status_code == 403

    # Enroll and complete only 1 of 2 lessons -> rejected
    await async_client.post(f"/api/v1/courses/{course_id}/enroll", cookies=cookies_a, headers=headers_a)
    await async_client.post(f"/api/v1/lessons/l1/complete", json={"course_id": str(course_id)}, cookies=cookies_a, headers=headers_a)
    incomplete = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "course_completion", "entity_id": str(course_id)},
        cookies=cookies_a,
        headers=headers_a,
    )
    assert incomplete.status_code == 400

    # Complete lesson 2 -> eligible!
    await async_client.post(f"/api/v1/lessons/l2/complete", json={"course_id": str(course_id)}, cookies=cookies_a, headers=headers_a)
    issued = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "course_completion", "entity_id": str(course_id)},
        cookies=cookies_a,
        headers=headers_a,
    )
    assert issued.status_code == 201
    cert = issued.json()["data"]
    assert cert["certificate_id"].startswith("SSAI-")
    assert len(cert["verification_code"]) >= 16
    assert cert["recipient_name_snapshot"] == "Priya Sharma"
    assert cert["entity_title_snapshot"] == "Applied Data Analysis"

    # Duplicate prevention
    dup = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "course_completion", "entity_id": str(course_id)},
        cookies=cookies_a,
        headers=headers_a,
    )
    assert dup.status_code == 409

    # PDF Download by owner succeeds
    pdf_res = await async_client.get(
        f"/api/v1/certificates/{cert['certificate_id']}/download",
        cookies=cookies_a,
        headers=headers_a,
    )
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF-")

    # Cross-user download blocked
    other_pdf = await async_client.get(
        f"/api/v1/certificates/{cert['certificate_id']}/download",
        cookies=cookies_b,
        headers=headers_b,
    )
    assert other_pdf.status_code == 403

    # Public verification (no auth) exposes no email or user_id
    pub_verify = await async_client.get(f"/api/v1/certificates/verify/{cert['verification_code']}")
    assert pub_verify.status_code == 200
    vd = pub_verify.json()["data"]
    assert vd["valid"] is True
    assert vd["recipient_name"] == "Priya Sharma"
    assert vd["program_title"] == "Applied Data Analysis"
    assert "email" not in vd
    assert "user_id" not in vd

    # Invalid verification code
    bad_verify = await async_client.get("/api/v1/certificates/verify/nonexistent-code")
    assert bad_verify.status_code == 200
    assert bad_verify.json()["data"]["valid"] is False


async def test_roadmap_certificate_and_admin_revocation(async_client, isolated_test_db):
    user, headers, cookies = await _register_and_login(async_client, "cert_rm@test.com", "Roadmap Earner")

    rm_id = uuid4()
    await isolated_test_db.learning_roadmaps.insert_one(
        {
            "_id": rm_id,
            "user_id": UUID(user["id"]),
            "title": "Fullstack Python Roadmap",
            "topic": "Python",
            "status": "completed",
            "progress_percentage": 100,
            "milestones": [{"title": "Step 1", "completed": True}],
        }
    )

    issued = await async_client.post(
        "/api/v1/certificates/issue",
        json={"certificate_type": "roadmap_completion", "entity_id": str(rm_id)},
        cookies=cookies,
        headers=headers,
    )
    assert issued.status_code == 201
    cert = issued.json()["data"]

    # Non-admin cannot revoke
    non_admin_revoke = await async_client.post(
        f"/api/v1/certificates/{cert['certificate_id']}/revoke",
        json={"reason": "Unauthorized attempt"},
        cookies=cookies,
        headers=headers,
    )
    assert non_admin_revoke.status_code == 403

    # Admin user revokes certificate
    admin, admin_headers, admin_cookies = await _register_and_login(async_client, "admin_cert@test.com", "Platform Admin")
    await isolated_test_db.users.update_one({"_id": UUID(admin["id"])}, {"$set": {"role": "admin"}})

    revoked = await async_client.post(
        f"/api/v1/certificates/{cert['certificate_id']}/revoke",
        json={"reason": "Issued in error during audit"},
        cookies=admin_cookies,
        headers=admin_headers,
    )
    assert revoked.status_code == 200
    assert revoked.json()["data"]["status"] == "revoked"

    # Public verification now reflects revoked status
    pub_verify = await async_client.get(f"/api/v1/certificates/verify/{cert['verification_code']}")
    assert pub_verify.status_code == 200
    vd = pub_verify.json()["data"]
    assert vd["valid"] is False
    assert vd["status"] == "revoked"
    assert vd["revocation_reason"] == "Issued in error during audit"
