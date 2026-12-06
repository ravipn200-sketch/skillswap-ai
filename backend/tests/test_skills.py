import httpx

from app.core.config import get_settings

STRONG_PW = "SkillSwap@2026"


async def _register_user(client: httpx.AsyncClient, name: str, email: str) -> dict:
    res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": STRONG_PW,
            "confirm_password": STRONG_PW,
        },
    )
    assert res.status_code == 201
    settings = get_settings()
    return {
        "user": res.json()["data"]["user"],
        "csrf": res.cookies.get(settings.CSRF_COOKIE_NAME),
    }


async def test_1_public_skill_catalog_retrieval(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["total"] >= 19
    assert len(data["items"]) > 0
    assert "created_by" not in data["items"][0]


async def test_2_category_retrieval(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/categories")
    assert res.status_code == 200
    cats = res.json()["data"]
    assert len(cats) == 12
    names = [c["name"] for c in cats]
    assert "Technology" in names
    assert "Practical & Life Skills" in names
    assert "Music & Performing Arts" in names


async def test_3_search_by_name(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/search?q=Guitar")
    assert res.status_code == 200
    items = res.json()["data"]["items"]
    assert any(item["name"] == "Guitar" for item in items)


async def test_4_case_insensitive_search(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/search?q=kAnNaDa")
    assert res.status_code == 200
    items = res.json()["data"]["items"]
    assert any(item["name"] == "Kannada Language" for item in items)


async def test_5_partial_matching(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/search?q=design")
    assert res.status_code == 200
    names = {item["name"] for item in res.json()["data"]["items"]}
    assert {"UI/UX Design", "Graphic Design", "Interior Design", "Product Design"}.issubset(names)


async def test_6_category_filtering(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills?category=Practical+%26+Life+Skills")
    assert res.status_code == 200
    items = res.json()["data"]["items"]
    assert len(items) >= 3
    assert all(item["category"] == "Practical & Life Skills" for item in items)


async def test_7_pagination(async_client: httpx.AsyncClient):
    p1 = await async_client.get("/api/v1/skills?page=1&limit=5")
    p2 = await async_client.get("/api/v1/skills?page=2&limit=5")
    assert p1.status_code == 200 and p2.status_code == 200
    d1, d2 = p1.json()["data"], p2.json()["data"]
    assert len(d1["items"]) == 5
    assert len(d2["items"]) == 5
    ids1 = {i["skill_id"] for i in d1["items"]}
    ids2 = {i["skill_id"] for i in d2["items"]}
    assert ids1.isdisjoint(ids2)


async def test_8_skill_details_and_related(async_client: httpx.AsyncClient):
    catalog = (await async_client.get("/api/v1/skills/search?q=Python")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    detail = await async_client.get(f"/api/v1/skills/{skill_id}")
    assert detail.status_code == 200
    assert detail.json()["data"]["name"] == "Python Programming"

    related = await async_client.get(f"/api/v1/skills/{skill_id}/related")
    assert related.status_code == 200
    assert all(item["skill_id"] != skill_id for item in related.json()["data"])


async def test_9_invalid_skill_id(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/not-a-valid-object-id")
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "INVALID_SKILL_ID"

    missing = await async_client.get("/api/v1/skills/00000000-0000-0000-0000-000000000000")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "SKILL_NOT_FOUND"


async def test_10_custom_skill_submission(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Creator", "creator@example.com")
    res = await async_client.post(
        "/api/v1/skills/custom",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "name": "Pottery & Ceramics",
            "category": "Creative Arts & Design",
            "subcategory": "Sculpture",
            "description": "Learn wheel throwing, hand-building, and glazing ceramic pieces.",
            "difficulty_level": "Beginner",
            "tags": ["pottery", "ceramics", "clay"],
        },
    )
    assert res.status_code == 201
    skill = res.json()["data"]
    assert skill["is_custom"] is True
    assert skill["is_verified"] is False
    assert skill["moderation_status"] == "pending_review"


async def test_11_duplicate_custom_skill_prevention(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Dup Creator", "dupcreator@example.com")
    res = await async_client.post(
        "/api/v1/skills/custom",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "name": "  python   programming ",
            "category": "Technology",
            "description": "Duplicate of existing Python Programming skill.",
            "difficulty_level": "Beginner",
        },
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SKILL_ALREADY_EXISTS"
    assert res.json()["error"]["details"]["existing_skill"]["name"] == "Python Programming"


async def test_12_authentication_requirements(async_client: httpx.AsyncClient):
    catalog = (await async_client.get("/api/v1/skills?limit=1")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    assert (await async_client.get("/api/v1/skills/saved")).status_code == 401
    assert (await async_client.post(f"/api/v1/skills/{skill_id}/save")).status_code == 401
    assert (await async_client.delete(f"/api/v1/skills/{skill_id}/save")).status_code == 401
    assert (
        await async_client.post(
            "/api/v1/skills/custom",
            json={
                "name": "Origami",
                "category": "Creative Arts & Design",
                "description": "Paper folding art for all skill levels.",
            },
        )
    ).status_code == 401
    assert (
        await async_client.post(f"/api/v1/skills/{skill_id}/add-to-learning", json={})
    ).status_code == 401
    assert (
        await async_client.post(f"/api/v1/skills/{skill_id}/add-to-teaching", json={})
    ).status_code == 401


async def test_13_and_14_save_and_remove_saved_skill(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Saver", "saver@example.com")
    catalog = (await async_client.get("/api/v1/skills?limit=1")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    save_res = await async_client.post(
        f"/api/v1/skills/{skill_id}/save",
        headers={"X-CSRF-Token": session["csrf"]},
    )
    assert save_res.status_code == 200
    assert save_res.json()["data"]["is_saved"] is True

    saved_list = (await async_client.get("/api/v1/skills/saved")).json()["data"]
    assert len(saved_list) == 1
    assert saved_list[0]["skill_id"] == skill_id

    del_res = await async_client.delete(
        f"/api/v1/skills/{skill_id}/save",
        headers={"X-CSRF-Token": session["csrf"]},
    )
    assert del_res.status_code == 200

    saved_after = (await async_client.get("/api/v1/skills/saved")).json()["data"]
    assert saved_after == []


async def test_15_add_to_learning_goals_preserves_profile_and_prevents_duplicates(
    async_client: httpx.AsyncClient,
):
    session = await _register_user(async_client, "Learner", "learner@example.com")
    await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"country": "India", "biography": "Keep this bio intact."},
    )

    catalog = (await async_client.get("/api/v1/skills/search?q=Cooking")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    add_res = await async_client.post(
        f"/api/v1/skills/{skill_id}/add-to-learning",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"priority": "High"},
    )
    assert add_res.status_code == 200
    profile = add_res.json()["data"]
    assert profile["country"] == "India"
    assert profile["biography"] == "Keep this bio intact."
    assert len(profile["learning_goals"]) == 1
    assert profile["learning_goals"][0]["skill_name"] == "Cooking"

    dup_res = await async_client.post(
        f"/api/v1/skills/{skill_id}/add-to-learning",
        headers={"X-CSRF-Token": session["csrf"]},
        json={},
    )
    assert dup_res.status_code == 409
    assert dup_res.json()["error"]["code"] == "DUPLICATE_LEARNING_GOAL"


async def test_16_add_to_teaching_skills_prevents_duplicates(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Teacher", "teacher@example.com")
    catalog = (await async_client.get("/api/v1/skills/search?q=Guitar")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    add_res = await async_client.post(
        f"/api/v1/skills/{skill_id}/add-to-teaching",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"proficiency_level": "Advanced", "teaching_experience": "4 years"},
    )
    assert add_res.status_code == 200
    assert len(add_res.json()["data"]["teaching_skills"]) == 1

    dup_res = await async_client.post(
        f"/api/v1/skills/{skill_id}/add-to-teaching",
        headers={"X-CSRF-Token": session["csrf"]},
        json={},
    )
    assert dup_res.status_code == 409
    assert dup_res.json()["error"]["code"] == "DUPLICATE_TEACHING_SKILL"


async def test_17_cross_user_saved_skills_isolation(async_client: httpx.AsyncClient):
    user_a = await _register_user(async_client, "User A", "a@example.com")
    catalog = (await async_client.get("/api/v1/skills?limit=1")).json()["data"]["items"]
    skill_id = catalog[0]["skill_id"]

    await async_client.post(
        f"/api/v1/skills/{skill_id}/save",
        headers={"X-CSRF-Token": user_a["csrf"]},
    )
    async_client.cookies.clear()

    user_b = await _register_user(async_client, "User B", "b@example.com")
    b_saved = (await async_client.get("/api/v1/skills/saved")).json()["data"]
    assert b_saved == []

    # User B deleting skill_id must not affect User A's saved skills
    await async_client.delete(
        f"/api/v1/skills/{skill_id}/save",
        headers={"X-CSRF-Token": user_b["csrf"]},
    )
    async_client.cookies.clear()
    await async_client.post(
        "/api/v1/auth/login",
        json={"email": "a@example.com", "password": STRONG_PW},
    )
    a_saved = (await async_client.get("/api/v1/skills/saved")).json()["data"]
    assert len(a_saved) == 1


async def test_18_empty_search_results(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/skills/search?q=xyznonexistentskill999")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["total"] == 0
    assert data["items"] == []
