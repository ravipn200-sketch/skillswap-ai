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


async def test_community_creation_discovery_privacy_and_membership(async_client: httpx.AsyncClient):
    owner = await _register(async_client, "Owner", "comm_owner@example.com")

    pub = await async_client.post(
        "/api/v1/communities",
        headers={"X-CSRF-Token": owner["csrf"]},
        json={
            "name": "Python Developers",
            "description": "Share Python tips, backend projects, and study questions.",
            "category": "Technology",
            "visibility": "public",
        },
    )
    assert pub.status_code == 201
    pub_id = pub.json()["data"]["community_id"]

    priv = await async_client.post(
        "/api/v1/communities",
        headers={"X-CSRF-Token": owner["csrf"]},
        json={
            "name": "Private Study Circle",
            "description": "Invite or member-only study circle.",
            "category": "Academic Subjects",
            "visibility": "private",
        },
    )
    assert priv.status_code == 201
    priv_id = priv.json()["data"]["community_id"]

    # Public discovery hides private communities from non-members
    async_client.cookies.clear()
    disc = await async_client.get("/api/v1/communities")
    assert disc.json()["data"]["total"] == 1
    assert (await async_client.get(f"/api/v1/communities/{priv_id}")).status_code == 403

    # Member joins public community; duplicate join prevented
    member = await _register(async_client, "Member", "comm_member@example.com")
    j1 = await async_client.post(
        f"/api/v1/communities/{pub_id}/join",
        headers={"X-CSRF-Token": member["csrf"]},
    )
    assert j1.status_code == 200
    j2 = await async_client.post(
        f"/api/v1/communities/{pub_id}/join",
        headers={"X-CSRF-Token": member["csrf"]},
    )
    assert j2.status_code == 409


async def test_posts_comments_reactions_and_moderator_permissions(async_client: httpx.AsyncClient):
    owner = await _register(async_client, "Owner", "mod_owner@example.com")
    comm = await async_client.post(
        "/api/v1/communities",
        headers={"X-CSRF-Token": owner["csrf"]},
        json={
            "name": "Graphic Design Guild",
            "description": "Discuss branding, typography, and layout systems.",
            "category": "Creative Arts & Design",
            "visibility": "public",
        },
    )
    comm_id = comm.json()["data"]["community_id"]

    async_client.cookies.clear()
    m1 = await _register(async_client, "Member One", "m1@example.com")
    await async_client.post(f"/api/v1/communities/{comm_id}/join", headers={"X-CSRF-Token": m1["csrf"]})

    post_res = await async_client.post(
        f"/api/v1/communities/{comm_id}/posts",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"title": "Typography Question", "content": "Best font pairings?", "post_type": "question"},
    )
    assert post_res.status_code == 201
    post_id = post_res.json()["data"]["post_id"]

    # Author edits own post
    edit_res = await async_client.put(
        f"/api/v1/posts/{post_id}",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"title": "Updated Typography Question"},
    )
    assert edit_res.status_code == 200

    # Normal member cannot pin post
    pin_fail = await async_client.put(
        f"/api/v1/posts/{post_id}",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"pinned": True},
    )
    assert pin_fail.status_code == 403

    # Comment & toggle reaction
    c_res = await async_client.post(
        f"/api/v1/posts/{post_id}/comments",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"content": "Try Plus Jakarta Sans + Inter!"},
    )
    assert c_res.status_code == 201

    r1 = await async_client.post(
        f"/api/v1/posts/{post_id}/reactions",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"reaction_type": "like"},
    )
    assert r1.json()["data"]["reaction_count"] == 1
    r2 = await async_client.post(
        f"/api/v1/posts/{post_id}/reactions",
        headers={"X-CSRF-Token": m1["csrf"]},
        json={"reaction_type": "like"},
    )
    assert r2.json()["data"]["reaction_count"] == 0

    # Another normal member cannot delete m1's post
    async_client.cookies.clear()
    m2 = await _register(async_client, "Member Two", "m2@example.com")
    await async_client.post(f"/api/v1/communities/{comm_id}/join", headers={"X-CSRF-Token": m2["csrf"]})
    del_fail = await async_client.delete(f"/api/v1/posts/{post_id}", headers={"X-CSRF-Token": m2["csrf"]})
    assert del_fail.status_code == 403

    # Owner promotes m2 to moderator -> m2 can delete post
    csrf_owner = await _login(async_client, "mod_owner@example.com")
    await async_client.post(
        f"/api/v1/communities/{comm_id}/moderators",
        headers={"X-CSRF-Token": csrf_owner},
        json={"user_id": m2["user"]["id"], "role": "moderator"},
    )
    csrf_m2 = await _login(async_client, "m2@example.com")
    del_ok = await async_client.delete(f"/api/v1/posts/{post_id}", headers={"X-CSRF-Token": csrf_m2})
    assert del_ok.status_code == 200
