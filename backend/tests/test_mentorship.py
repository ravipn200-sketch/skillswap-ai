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


async def test_mentor_discovery_requests_and_authorization(async_client: httpx.AsyncClient):
    mentor = await _register(async_client, "Mentor Maya", "mentor@example.com")
    await async_client.put(
        "/api/v1/mentorship/profile",
        headers={"X-CSRF-Token": mentor["csrf"]},
        json={
            "is_active": True,
            "skills_mentored": ["Python", "FastAPI"],
            "available_days": ["Monday", "Wednesday"],
            "timezone": "Asia/Kolkata",
        },
    )

    async_client.cookies.clear()
    learner = await _register(async_client, "Learner Leo", "leo@example.com")
    mentors = await async_client.get("/api/v1/mentorship/mentors?skill=Python")
    assert mentors.status_code == 200
    assert len(mentors.json()["data"]) == 1

    # Send mentorship request & prevent duplicate
    req1 = await async_client.post(
        "/api/v1/mentorship/requests",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"mentor_id": mentor["user"]["id"], "skill_name": "Python", "message": "Help with APIs"},
    )
    assert req1.status_code == 201
    req_id = req1.json()["data"]["request_id"]

    req2 = await async_client.post(
        "/api/v1/mentorship/requests",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"mentor_id": mentor["user"]["id"], "skill_name": "Python"},
    )
    assert req2.status_code == 409

    # Learner cannot accept own request
    unauth = await async_client.post(
        f"/api/v1/mentorship/requests/{req_id}/respond",
        headers={"X-CSRF-Token": learner["csrf"]},
        json={"decision": "accept"},
    )
    assert unauth.status_code == 403

    # Mentor accepts -> relationship created
    csrf_m = await _login(async_client, "mentor@example.com")
    acc = await async_client.post(
        f"/api/v1/mentorship/requests/{req_id}/respond",
        headers={"X-CSRF-Token": csrf_m},
        json={"decision": "accept"},
    )
    assert acc.status_code == 200
    rels = await async_client.get("/api/v1/mentorship/relationships")
    assert len(rels.json()["data"]) == 1


async def test_session_scheduling_timezone_and_authorization(async_client: httpx.AsyncClient):
    u1 = await _register(async_client, "Organizer", "org@example.com")
    async_client.cookies.clear()
    u2 = await _register(async_client, "Participant", "part@example.com")
    async_client.cookies.clear()
    outsider = await _register(async_client, "Outsider", "out_sess@example.com")

    csrf_u1 = await _login(async_client, "org@example.com")
    # Invalid timezone rejected
    bad_tz = await async_client.post(
        "/api/v1/sessions",
        headers={"X-CSRF-Token": csrf_u1},
        json={
            "participant_ids": [u2["user"]["id"]],
            "title": "Python Mentoring",
            "session_type": "mentorship",
            "scheduled_start": "2026-12-10T10:00:00Z",
            "scheduled_end": "2026-12-10T11:00:00Z",
            "timezone": "Fake/Zone",
        },
    )
    assert bad_tz.status_code == 422

    # Valid session created
    ok_sess = await async_client.post(
        "/api/v1/sessions",
        headers={"X-CSRF-Token": csrf_u1},
        json={
            "participant_ids": [u2["user"]["id"]],
            "title": "Python Mentoring",
            "session_type": "mentorship",
            "scheduled_start": "2026-12-10T10:00:00Z",
            "scheduled_end": "2026-12-10T11:00:00Z",
            "timezone": "Asia/Kolkata",
        },
    )
    assert ok_sess.status_code == 201
    sess_id = ok_sess.json()["data"]["session_id"]

    # Outsider cannot view or cancel
    csrf_out = await _login(async_client, "out_sess@example.com")
    assert (await async_client.get(f"/api/v1/sessions/{sess_id}")).status_code == 403
    assert (
        await async_client.post(
            f"/api/v1/sessions/{sess_id}/cancel",
            headers={"X-CSRF-Token": csrf_out},
        )
    ).status_code == 403
