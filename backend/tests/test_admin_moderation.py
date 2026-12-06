from uuid import UUID, uuid4
from app.core.config import get_settings


async def _register_and_login(async_client, email: str, name: str, isolated_test_db=None, role: str = None):
    res = await async_client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!", "confirm_password": "Password123!"},
    )
    uid = res.json()["data"]["user"]["id"]
    if role and isolated_test_db is not None:
        await isolated_test_db.users.update_one({"_id": UUID(uid)}, {"$set": {"role": role}})

    async_client.cookies.clear()
    login = await async_client.post("/api/v1/auth/login", json={"email": email, "password": "Password123!"})
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    return login.json()["data"]["user"], headers, dict(login.cookies)


async def test_skill_course_report_and_certificate_moderation(async_client, isolated_test_db):
    mod, h_mod, c_mod = await _register_and_login(async_client, "m_mod@test.com", "Mod", isolated_test_db, "moderator")
    adm, h_adm, c_adm = await _register_and_login(async_client, "m_adm@test.com", "Adm", isolated_test_db, "admin")

    # 1. Pending skill approval
    skill_id = uuid4()
    await isolated_test_db.skills.insert_one(
        {
            "_id": skill_id,
            "name": "Rust Systems",
            "normalized_name": "rust_systems",
            "category": "Technology",
            "moderation_status": "pending",
        }
    )
    sk_app = await async_client.post(
        f"/api/v1/admin/skills/{skill_id}/approve",
        json={"reason": "Valid technical skill", "verified": True},
        cookies=c_mod,
        headers=h_mod,
    )
    assert sk_app.status_code == 200
    assert sk_app.json()["data"]["moderation_status"] == "approved"

    # 2. Course approval & rejection
    c1_id = uuid4()
    c2_id = uuid4()
    await isolated_test_db.courses.insert_one({"_id": c1_id, "title": "Rust 101", "slug": "rust-101", "status": "pending_review", "is_published": False})
    await isolated_test_db.courses.insert_one({"_id": c2_id, "title": "Spam Course", "slug": "spam-course", "status": "pending_review", "is_published": False})

    c_app = await async_client.post(f"/api/v1/admin/courses/{c1_id}/approve", json={"reason": "Meets quality guidelines"}, cookies=c_mod, headers=h_mod)
    assert c_app.status_code == 200
    assert c_app.json()["data"]["is_published"] is True

    c_rej = await async_client.post(f"/api/v1/admin/courses/{c2_id}/reject", json={"reason": "Insufficient curriculum", "status_target": "rejected"}, cookies=c_mod, headers=h_mod)
    assert c_rej.status_code == 200
    assert c_rej.json()["data"]["status"] == "rejected"

    # 3. Report assign & resolve
    rep_id = uuid4()
    post_id = uuid4()
    await isolated_test_db.community_posts.insert_one({"_id": post_id, "title": "Bad post", "is_removed": False})
    await isolated_test_db.content_reports.insert_one(
        {
            "_id": rep_id,
            "target_type": "post",
            "target_id": str(post_id),
            "reason": "Harassment",
            "reporter_id": UUID(adm["id"]),
            "status": "pending",
        }
    )

    rep_assign = await async_client.post(f"/api/v1/admin/reports/{rep_id}/assign", json={}, cookies=c_mod, headers=h_mod)
    assert rep_assign.status_code == 200
    assert rep_assign.json()["data"]["status"] == "under_review"

    rep_res = await async_client.post(
        f"/api/v1/admin/reports/{rep_id}/resolve",
        json={"status": "resolved", "resolution_notes": "Removed violating post", "action_taken": "remove_content"},
        cookies=c_mod,
        headers=h_mod,
    )
    assert rep_res.status_code == 200
    assert rep_res.json()["data"]["status"] == "resolved"
    post_doc = await isolated_test_db.community_posts.find_one({"_id": post_id})
    assert post_doc["is_removed"] is True

    # 4. Certificate revocation permission check
    cert_id = "SSAI-TESTCERT01"
    await isolated_test_db.certificates.insert_one(
        {
            "_id": uuid4(),
            "certificate_id": cert_id,
            "verification_code": "verif-test-01",
            "user_id": UUID(mod["id"]),
            "status": "issued",
        }
    )
    mod_rev = await async_client.post(
        f"/api/v1/admin/certificates/{cert_id}/revoke",
        json={"reason": "Moderator cannot revoke"},
        cookies=c_mod,
        headers=h_mod,
    )
    assert mod_rev.status_code == 403

    adm_rev = await async_client.post(
        f"/api/v1/admin/certificates/{cert_id}/revoke",
        json={"reason": "Policy violation confirmed"},
        cookies=c_adm,
        headers=h_adm,
    )
    assert adm_rev.status_code == 200
    assert adm_rev.json()["data"]["status"] == "revoked"
