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


async def test_user_suspension_restoration_and_secret_protection(async_client, isolated_test_db):
    target, h_target, c_target = await _register_and_login(async_client, "target_u@test.com", "Target User")
    admin, h_adm, c_adm = await _register_and_login(async_client, "u_admin@test.com", "User Admin", isolated_test_db, "admin")
    sup, h_sup, c_sup = await _register_and_login(async_client, "u_sup@test.com", "Super Admin", isolated_test_db, "super_admin")

    # Users list never exposes password_hash
    users_res = await async_client.get("/api/v1/admin/users", cookies=c_adm, headers=h_adm)
    assert users_res.status_code == 200
    for u in users_res.json()["data"]["items"]:
        assert "password_hash" not in u
        assert "password" not in u

    # Admin cannot suspend super_admin
    sup_susp = await async_client.post(
        f"/api/v1/admin/users/{sup['id']}/suspend",
        json={"reason": "Attempt on super admin"},
        cookies=c_adm,
        headers=h_adm,
    )
    assert sup_susp.status_code == 403

    # Admin suspends target user -> immediately invalidates target's session & login
    susp = await async_client.post(
        f"/api/v1/admin/users/{target['id']}/suspend",
        json={"reason": "Repeated spam violations"},
        cookies=c_adm,
        headers=h_adm,
    )
    assert susp.status_code == 200
    assert susp.json()["data"]["account_status"] == "suspended"

    blocked_me = await async_client.get("/api/v1/auth/me", cookies=c_target, headers=h_target)
    assert blocked_me.status_code == 403

    # Restore user -> can login again
    rest = await async_client.post(
        f"/api/v1/admin/users/{target['id']}/restore",
        json={"reason": "Appeal accepted"},
        cookies=c_adm,
        headers=h_adm,
    )
    assert rest.status_code == 200
    assert rest.json()["data"]["account_status"] == "active"

    async_client.cookies.clear()
    relogin = await async_client.post("/api/v1/auth/login", json={"email": "target_u@test.com", "password": "Password123!"})
    assert relogin.status_code == 200
