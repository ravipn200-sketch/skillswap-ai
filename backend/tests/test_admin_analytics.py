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


async def test_admin_analytics_empty_state_and_ai_secret_protection(async_client, isolated_test_db):
    _, h_adm, c_adm = await _register_and_login(async_client, "ana_adm@test.com", "Ana Admin", isolated_test_db, "admin")

    ov = await async_client.get("/api/v1/admin/overview", cookies=c_adm, headers=h_adm)
    assert ov.status_code == 200
    od = ov.json()["data"]
    assert od["total_users"] == 1
    assert od["published_courses"] == 0
    assert od["total_enrollments"] == 0

    ana = await async_client.get("/api/v1/admin/analytics", cookies=c_adm, headers=h_adm)
    assert ana.status_code == 200
    ad = ana.json()["data"]
    assert ad["course_engagement"]["completion_rate"] == 0.0
    assert ad["enrollment_trends"] == []

    ai = await async_client.get("/api/v1/admin/ai-usage", cookies=c_adm, headers=h_adm)
    assert ai.status_code == 200
    ai_data = ai.json()["data"]
    assert "api_key" not in ai_data
    assert "AI_API_KEY" not in ai_data
    assert "provider" in ai_data
    assert "model" in ai_data
