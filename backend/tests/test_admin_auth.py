from uuid import UUID, uuid4
from app.core.config import get_settings


async def _register_and_login(async_client, email: str, name: str, isolated_test_db=None, role: str = None):
    res = await async_client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!", "confirm_password": "Password123!"},
    )
    assert res.status_code == 201
    uid = res.json()["data"]["user"]["id"]
    if role and isolated_test_db is not None:
        await isolated_test_db.users.update_one({"_id": UUID(uid)}, {"$set": {"role": role}})

    async_client.cookies.clear()
    login = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert login.status_code == 200
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    return login.json()["data"]["user"], headers, dict(login.cookies)


async def test_unauthenticated_and_non_admin_rejected(async_client, isolated_test_db):
    # 1. Unauthenticated
    unauth = await async_client.get("/api/v1/admin/overview")
    assert unauth.status_code == 401

    # 2. Student / learner cannot access
    _, h_stu, c_stu = await _register_and_login(async_client, "stu@test.com", "Student")
    r_stu = await async_client.get("/api/v1/admin/overview", cookies=c_stu, headers=h_stu)
    assert r_stu.status_code == 403

    # 3. Instructor cannot access
    _, h_ins, c_ins = await _register_and_login(async_client, "ins@test.com", "Instructor", isolated_test_db, "instructor")
    r_ins = await async_client.get("/api/v1/admin/overview", cookies=c_ins, headers=h_ins)
    assert r_ins.status_code == 403


async def test_rbac_permission_boundaries_and_escalation_prevention(async_client, isolated_test_db):
    stu, h_stu, c_stu = await _register_and_login(async_client, "esc_stu@test.com", "Student")
    mod, h_mod, c_mod = await _register_and_login(async_client, "mod@test.com", "Moderator", isolated_test_db, "moderator")
    adm, h_adm, c_adm = await _register_and_login(async_client, "adm@test.com", "Admin", isolated_test_db, "admin")
    sup, h_sup, c_sup = await _register_and_login(async_client, "sup@test.com", "SuperAdmin", isolated_test_db, "super_admin")

    # Role escalation prevention: student & admin cannot change roles
    r_stu_esc = await async_client.patch(
        f"/api/v1/admin/users/{stu['id']}/role",
        json={"role": "super_admin", "reason": "Self promote"},
        cookies=c_stu,
        headers=h_stu,
    )
    assert r_stu_esc.status_code == 403

    r_adm_esc = await async_client.patch(
        f"/api/v1/admin/users/{adm['id']}/role",
        json={"role": "super_admin", "reason": "Admin promote"},
        cookies=c_adm,
        headers=h_adm,
    )
    assert r_adm_esc.status_code == 403

    # Moderator can review reports/skills/overview, but cannot suspend users or view audit logs
    assert (await async_client.get("/api/v1/admin/overview", cookies=c_mod, headers=h_mod)).status_code == 200
    assert (await async_client.get("/api/v1/admin/audit-logs", cookies=c_mod, headers=h_mod)).status_code == 403
    assert (
        await async_client.post(
            f"/api/v1/admin/users/{stu['id']}/suspend",
            json={"reason": "Mod attempt"},
            cookies=c_mod,
            headers=h_mod,
        )
    ).status_code == 403

    # Admin can view audit logs
    assert (await async_client.get("/api/v1/admin/audit-logs", cookies=c_adm, headers=h_adm)).status_code == 200

    # Super admin can change roles, but cannot demote last active super_admin
    last_sup = await async_client.patch(
        f"/api/v1/admin/users/{sup['id']}/role",
        json={"role": "admin", "reason": "Demote self"},
        cookies=c_sup,
        headers=h_sup,
    )
    assert last_sup.status_code == 400

    promote = await async_client.patch(
        f"/api/v1/admin/users/{stu['id']}/role",
        json={"role": "moderator", "reason": "Trusted community moderator"},
        cookies=c_sup,
        headers=h_sup,
    )
    assert promote.status_code == 200
    assert promote.json()["data"]["role"] == "moderator"
