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


async def test_audit_log_creation_access_and_immutability(async_client, isolated_test_db):
    target, _, _ = await _register_and_login(async_client, "aud_t@test.com", "Target")
    mod, h_mod, c_mod = await _register_and_login(async_client, "aud_mod@test.com", "Mod", isolated_test_db, "moderator")
    adm, h_adm, c_adm = await _register_and_login(async_client, "aud_adm@test.com", "Admin", isolated_test_db, "admin")

    # Moderator cannot read audit logs
    assert (await async_client.get("/api/v1/admin/audit-logs", cookies=c_mod, headers=h_mod)).status_code == 403

    # Admin action creates audit log
    await async_client.post(
        f"/api/v1/admin/users/{target['id']}/suspend",
        json={"reason": "Audit trail verification"},
        cookies=c_adm,
        headers=h_adm,
    )

    logs_res = await async_client.get("/api/v1/admin/audit-logs", cookies=c_adm, headers=h_adm)
    assert logs_res.status_code == 200
    logs = logs_res.json()["data"]
    assert len(logs) >= 1
    assert logs[0]["action"] == "user_suspended"
    assert logs[0]["reason"] == "Audit trail verification"

    # Audit logs are immutable (no DELETE or PATCH endpoints exist)
    del_res = await async_client.delete("/api/v1/admin/audit-logs", cookies=c_adm, headers=h_adm)
    assert del_res.status_code == 405
