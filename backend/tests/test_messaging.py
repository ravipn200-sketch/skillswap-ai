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


async def test_private_messaging_connection_gate_isolation_blocking_and_reporting(
    async_client: httpx.AsyncClient,
):
    mentor = await _register(async_client, "Mentor", "msg_m@example.com")
    await async_client.put(
        "/api/v1/mentorship/profile",
        headers={"X-CSRF-Token": mentor["csrf"]},
        json={"is_active": True, "skills_mentored": ["Cooking"]},
    )

    async_client.cookies.clear()
    learner = await _register(async_client, "Learner", "msg_l@example.com")

    # Unconnected users cannot start private messaging
    no_conn = await async_client.post(
        "/api/v1/messages/conversations",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"recipient_id": mentor["user"]["id"]},
    )
    assert no_conn.status_code == 403
    assert no_conn.json()["error"]["code"] == "CONNECTION_REQUIRED"

    # Connect via mentorship acceptance
    req = await async_client.post(
        "/api/v1/mentorship/requests",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"mentor_id": mentor["user"]["id"], "skill_name": "Cooking"},
    )
    req_id = req.json()["data"]["request_id"]
    csrf_m = await _login(async_client, "msg_m@example.com")
    await async_client.post(
        f"/api/v1/mentorship/requests/{req_id}/respond",
        headers={"X-CSRF-Token": csrf_m},
        json={"decision": "accept"},
    )

    # Start conversation & send message
    conv_res = await async_client.post(
        "/api/v1/messages/conversations",
        headers={"X-CSRF-Token": csrf_m},
        json={"recipient_id": learner["user"]["id"]},
    )
    assert conv_res.status_code == 201
    conv_id = conv_res.json()["data"]["conversation_id"]

    msg_res = await async_client.post(
        f"/api/v1/messages/conversations/{conv_id}/messages",
        headers={"X-CSRF-Token": csrf_m},
        json={"content": "Welcome! Ready for our first cooking session?"},
    )
    assert msg_res.status_code == 201
    msg_id = msg_res.json()["data"]["message_id"]

    # Outsider cannot read conversation
    async_client.cookies.clear()
    await _register(async_client, "Outsider", "msg_o@example.com")
    assert (await async_client.get(f"/api/v1/messages/conversations/{conv_id}")).status_code == 403

    # Learner reports message & blocks mentor -> subsequent message blocked
    csrf_l = await _login(async_client, "msg_l@example.com")
    rep = await async_client.post(
        "/api/v1/reports",
        headers={"X-CSRF-Token": csrf_l},
        json={"target_type": "message", "target_id": msg_id, "reason": "other", "details": "Test"},
    )
    assert rep.status_code == 201

    blk = await async_client.post(
        f"/api/v1/users/{mentor['user']['id']}/block",
        headers={"X-CSRF-Token": csrf_l},
    )
    assert blk.status_code == 200

    csrf_m2 = await _login(async_client, "msg_m@example.com")
    blocked_send = await async_client.post(
        f"/api/v1/messages/conversations/{conv_id}/messages",
        headers={"X-CSRF-Token": csrf_m2},
        json={"content": "Blocked message"},
    )
    assert blocked_send.status_code == 403
