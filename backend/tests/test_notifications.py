import httpx
from app.core.config import get_settings

STRONG_PW = "SkillSwap@2026"


async def _register(client: httpx.AsyncClient, name: str, email: str) -> dict:
    res = await client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": STRONG_PW, "confirm_password": STRONG_PW},
    )
    assert res.status_code == 201
    return {"user": res.json()["data"]["user"], "csrf": res.cookies.get(get_settings().CSRF_COOKIE_NAME)}


async def _login(client: httpx.AsyncClient, email: str) -> str:
    client.cookies.clear()
    res = await client.post("/api/v1/auth/login", json={"email": email, "password": STRONG_PW})
    assert res.status_code == 200
    return res.cookies.get(get_settings().CSRF_COOKIE_NAME)


async def test_notifications_creation_read_state_and_cross_user_isolation(
    async_client: httpx.AsyncClient,
):
    mentor = await _register(async_client, "Mentor", "notif_m@example.com")
    await async_client.put(
        "/api/v1/mentorship/profile",
        headers={"X-CSRF-Token": mentor["csrf"]},
        json={"is_active": True, "skills_mentored": ["Guitar"]},
    )

    async_client.cookies.clear()
    learner = await _register(async_client, "Learner", "notif_l@example.com")
    await async_client.post(
        "/api/v1/mentorship/requests",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"mentor_id": mentor["user"]["id"], "skill_name": "Guitar"},
    )

    # Mentor received unread notification
    csrf_m = await _login(async_client, "notif_m@example.com")
    n_res = await async_client.get("/api/v1/notifications")
    assert n_res.status_code == 200
    data = n_res.json()["data"]
    assert data["unread_count"] == 1
    notif_id = data["items"][0]["notification_id"]

    # Learner cannot mark mentor's notification read
    csrf_l = await _login(async_client, "notif_l@example.com")
    assert (
        await async_client.post(
            f"/api/v1/notifications/{notif_id}/read",
            headers={"X-CSRF-Token": csrf_l},
        )
    ).status_code == 403

    # Mentor marks read -> unread_count becomes 0
    csrf_m2 = await _login(async_client, "notif_m@example.com")
    mark_res = await async_client.post(
        f"/api/v1/notifications/{notif_id}/read",
        headers={"X-CSRF-Token": csrf_m2},
    )
    assert mark_res.status_code == 200
    assert mark_res.json()["data"]["is_read"] is True
    assert (await async_client.get("/api/v1/notifications")).json()["data"]["unread_count"] == 0
