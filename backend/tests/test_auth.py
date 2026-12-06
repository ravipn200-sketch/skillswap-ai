from datetime import datetime, timedelta, timezone

import httpx
from uuid import UUID, uuid4

from app.core.config import get_settings
from app.core.security import create_access_token, generate_opaque_token, hash_token
from app.db.repositories import PostgresDatabaseAdapter

STRONG_PW = "SkillSwap@2026"
NEW_STRONG_PW = "NewSkill@2026!"


async def _register(
    client: httpx.AsyncClient,
    full_name: str = "Aarav Sharma",
    email: str = "aarav@example.com",
    password: str = STRONG_PW,
    confirm_password: str = STRONG_PW,
) -> httpx.Response:
    return await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "password": password,
            "confirm_password": confirm_password,
        },
    )


async def test_1_successful_registration(async_client: httpx.AsyncClient):
    res = await _register(
        async_client,
        full_name="  Aarav Sharma ",
        email="  Aarav.User@Example.COM ",
    )
    assert res.status_code == 201
    body = res.json()
    assert body["success"] is True
    user = body["data"]["user"]
    assert user["email"] == "aarav.user@example.com"
    assert user["full_name"] == "Aarav Sharma"
    assert user["role"] == "learner"
    assert user["is_verified"] is False
    assert "password_hash" not in user

    settings = get_settings()
    assert settings.AUTH_COOKIE_NAME in res.cookies
    assert settings.CSRF_COOKIE_NAME in res.cookies


async def test_2_duplicate_email_rejection(async_client: httpx.AsyncClient):
    first = await _register(async_client, email="dup@example.com")
    assert first.status_code == 201

    second = await _register(async_client, email="DUP@example.com")
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "EMAIL_ALREADY_EXISTS"


async def test_3_invalid_email_rejection(async_client: httpx.AsyncClient):
    res = await _register(async_client, email="not-an-email")
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_4_argon2_password_hashing_and_validation(
    async_client: httpx.AsyncClient, isolated_test_db: PostgresDatabaseAdapter
):
    weak_res = await _register(
        async_client,
        email="weak@example.com",
        password="password123",
        confirm_password="password123",
    )
    assert weak_res.status_code == 422

    mismatch_res = await _register(
        async_client,
        email="mismatch@example.com",
        password=STRONG_PW,
        confirm_password="Different@2026",
    )
    assert mismatch_res.status_code == 422

    ok_res = await _register(async_client, email="hash@example.com")
    assert ok_res.status_code == 201
    users = await isolated_test_db.users.find().to_list(10)
    stored = users[0]
    assert stored["password_hash"].startswith("$argon2")
    assert stored["password_hash"] != STRONG_PW


async def test_5_successful_login(async_client: httpx.AsyncClient):
    await _register(async_client, full_name="Maya Lin", email="maya@example.com")
    async_client.cookies.clear()

    res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "MAYA@example.com", "password": STRONG_PW},
    )
    assert res.status_code == 200
    assert res.json()["data"]["user"]["email"] == "maya@example.com"
    settings = get_settings()
    assert settings.AUTH_COOKIE_NAME in res.cookies
    assert settings.CSRF_COOKIE_NAME in res.cookies


async def test_6_incorrect_password_rejection(async_client: httpx.AsyncClient):
    await _register(async_client, email="wrongpw@example.com")
    async_client.cookies.clear()

    bad = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "wrongpw@example.com", "password": "WrongPassword!1"},
    )
    assert bad.status_code == 401
    assert bad.json()["error"]["message"] == "Invalid email or password."


async def test_7_current_authenticated_user(async_client: httpx.AsyncClient):
    await _register(async_client, full_name="Priya Patel", email="priya@example.com")
    me_res = await async_client.get("/api/v1/auth/me")
    assert me_res.status_code == 200
    data = me_res.json()["data"]
    assert data["email"] == "priya@example.com"
    assert data["full_name"] == "Priya Patel"
    assert "password_hash" not in data


async def test_8_unauthenticated_access_and_expired_jwt(async_client: httpx.AsyncClient):
    unauth = await async_client.get("/api/v1/auth/me")
    assert unauth.status_code == 401

    reg = await _register(async_client, email="expired@example.com")
    user_id = reg.json()["data"]["user"]["id"]
    async_client.cookies.clear()

    expired_bundle = create_access_token(
        subject=user_id,
        expires_delta=timedelta(minutes=-5),
    )
    exp_res = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_bundle['token']}"},
    )
    assert exp_res.status_code == 401
    assert exp_res.json()["error"]["code"] == "INVALID_TOKEN"


async def test_9_logout_and_token_revocation(async_client: httpx.AsyncClient):
    settings = get_settings()
    reg = await _register(async_client, email="liam@example.com")
    auth_cookie = reg.cookies.get(settings.AUTH_COOKIE_NAME)
    csrf_cookie = reg.cookies.get(settings.CSRF_COOKIE_NAME)

    logout_res = await async_client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": csrf_cookie},
    )
    assert logout_res.status_code == 200

    replay_res = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {auth_cookie}"},
    )
    assert replay_res.status_code == 401
    assert replay_res.json()["error"]["code"] == "TOKEN_REVOKED"


async def test_10_password_recovery_behavior(
    async_client: httpx.AsyncClient, isolated_test_db: PostgresDatabaseAdapter
):
    reg = await _register(async_client, email="elena@example.com")
    user_id = UUID(reg.json()["data"]["user"]["id"])
    async_client.cookies.clear()

    # Does not reveal whether email exists
    unknown = await async_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )
    assert unknown.status_code == 200

    # Expired reset token rejected
    expired_raw = generate_opaque_token(32)
    await isolated_test_db.password_resets.insert_one(
        {
            "_id": uuid4(),
            "user_id": user_id,
            "token_hash": hash_token(expired_raw),
            "used": False,
            "expires_at": datetime.now(timezone.utc) - timedelta(minutes=5),
            "created_at": datetime.now(timezone.utc) - timedelta(minutes=20),
        }
    )
    exp_res = await async_client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": expired_raw,
            "new_password": NEW_STRONG_PW,
            "confirm_password": NEW_STRONG_PW,
        },
    )
    assert exp_res.status_code == 400
    assert exp_res.json()["error"]["code"] == "EXPIRED_RESET_TOKEN"

    # Valid reset token succeeds once and rejects reuse
    valid_raw = generate_opaque_token(32)
    await isolated_test_db.password_resets.insert_one(
        {
            "_id": uuid4(),
            "user_id": user_id,
            "token_hash": hash_token(valid_raw),
            "used": False,
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15),
            "created_at": datetime.now(timezone.utc),
        }
    )
    ok_res = await async_client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": valid_raw,
            "new_password": NEW_STRONG_PW,
            "confirm_password": NEW_STRONG_PW,
        },
    )
    assert ok_res.status_code == 200

    reuse_res = await async_client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": valid_raw,
            "new_password": NEW_STRONG_PW,
            "confirm_password": NEW_STRONG_PW,
        },
    )
    assert reuse_res.status_code == 400
    assert reuse_res.json()["error"]["code"] == "INVALID_RESET_TOKEN"

    login_res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "elena@example.com", "password": NEW_STRONG_PW},
    )
    assert login_res.status_code == 200


async def test_11_csrf_protection(async_client: httpx.AsyncClient):
    await _register(async_client, email="csrf@example.com")
    # Cookie-authenticated state-changing request without X-CSRF-Token must fail
    res = await async_client.post("/api/v1/auth/logout")
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "CSRF_VALIDATION_FAILED"


async def test_12_rate_limiting(async_client: httpx.AsyncClient):
    for _ in range(10):
        res = await async_client.post(
            "/api/v1/auth/login",
            json={"email": "ratelimit@example.com", "password": "WrongPassword!1"},
        )
        assert res.status_code == 401

    blocked = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "ratelimit@example.com", "password": "WrongPassword!1"},
    )
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
