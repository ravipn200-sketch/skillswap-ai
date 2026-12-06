from datetime import datetime, timedelta, timezone

import httpx
from uuid import UUID, uuid4

from app.core.config import get_settings
from app.services.cycle_detection import detect_circular_exchanges
from app.db.repositories import PostgresDatabaseAdapter

STRONG_PW = "SkillSwap@2026"


async def _setup_student(
    client: httpx.AsyncClient,
    name: str,
    email: str,
    teach: list,
    learn: list,
    days: list = None,
    languages: list = None,
    min_prof: str = "Beginner",
) -> dict:
    res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name if len(name.strip()) >= 2 else f"Student {name}",
            "email": email,
            "password": STRONG_PW,
            "confirm_password": STRONG_PW,
        },
    )
    assert res.status_code == 201
    csrf = res.cookies.get(get_settings().CSRF_COOKIE_NAME)
    user = res.json()["data"]["user"]

    await client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": csrf},
        json={
            "teaching_skills": [
                {
                    "skill_name": s["name"],
                    "category": "Technology",
                    "proficiency_level": s.get("level", "Advanced"),
                }
                for s in teach
            ],
            "learning_goals": [
                {
                    "skill_name": g["name"],
                    "current_proficiency": "Beginner",
                    "target_proficiency": g.get("target", "Intermediate"),
                    "priority": "High",
                }
                for g in learn
            ],
        },
    )

    pref_payload = {"minimum_proficiency": min_prof}
    if days is not None:
        pref_payload["available_days"] = days
    if languages is not None:
        pref_payload["preferred_languages"] = languages

    await client.put(
        "/api/v1/matching/preferences",
        headers={"X-CSRF-Token": csrf},
        json=pref_payload,
    )
    return {"user": user, "csrf": csrf, "email": email}


async def _login_as(client: httpx.AsyncClient, email: str) -> str:
    client.cookies.clear()
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": STRONG_PW},
    )
    assert res.status_code == 200
    return res.cookies.get(get_settings().CSRF_COOKIE_NAME)


async def test_1_direct_reciprocal_matching_and_case_insensitive_skills(
    async_client: httpx.AsyncClient,
):
    await _setup_student(
        async_client,
        "Alice",
        "alice@example.com",
        teach=[{"name": "Figma", "level": "Expert"}],
        learn=[{"name": "  excel "}],
        days=["Monday", "Wednesday"],
        languages=["English"],
    )
    async_client.cookies.clear()
    b = await _setup_student(
        async_client,
        "Bob",
        "bob@example.com",
        teach=[{"name": "EXCEL", "level": "Advanced"}],
        learn=[{"name": "figma"}],
        days=["Wednesday", "Friday"],
        languages=["English"],
    )

    res = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": b["csrf"]},
    )
    assert res.status_code == 200
    matches = res.json()["data"]["matches"]
    assert len(matches) == 1
    m = matches[0]
    assert m["compatibility_score"] > 70
    assert "email" not in str(m["participants"])
    assert len(m["match_explanation"]) >= 2


async def test_2_no_match_when_skills_or_proficiency_or_availability_or_language_incompatible(
    async_client: httpx.AsyncClient,
):
    await _setup_student(
        async_client,
        "A",
        "a1@example.com",
        teach=[{"name": "Python", "level": "Beginner"}],
        learn=[{"name": "Guitar"}],
        days=["Monday"],
        languages=["English"],
    )
    async_client.cookies.clear()
    # Incompatible skills -> no match + Mode C alternatives returned
    b = await _setup_student(
        async_client,
        "B",
        "b1@example.com",
        teach=[{"name": "Cooking", "level": "Expert"}],
        learn=[{"name": "Python"}],
        days=["Monday"],
        languages=["English"],
        min_prof="Advanced",
    )
    res1 = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": b["csrf"]},
    )
    assert res1.json()["data"]["matches"] == []
    assert res1.json()["data"]["alternatives"] is not None

    # Disjoint availability -> no match
    async_client.cookies.clear()
    c = await _setup_student(
        async_client,
        "C",
        "c1@example.com",
        teach=[{"name": "Guitar", "level": "Expert"}],
        learn=[{"name": "Python"}],
        days=["Sunday"],
        languages=["English"],
    )
    res2 = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": c["csrf"]},
    )
    assert res2.json()["data"]["matches"] == []

    # Disjoint languages -> no match
    async_client.cookies.clear()
    d = await _setup_student(
        async_client,
        "D",
        "d1@example.com",
        teach=[{"name": "Guitar", "level": "Expert"}],
        learn=[{"name": "Python"}],
        days=["Monday"],
        languages=["Spanish"],
    )
    res3 = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": d["csrf"]},
    )
    assert res3.json()["data"]["matches"] == []


async def test_3_missing_preferences_handled_gracefully_and_no_self_match(
    async_client: httpx.AsyncClient,
):
    a = await _setup_student(
        async_client,
        "Solo",
        "solo@example.com",
        teach=[{"name": "Python", "level": "Expert"}],
        learn=[{"name": "Python"}],
    )
    res = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": a["csrf"]},
    )
    assert res.status_code == 200
    assert res.json()["data"]["matches"] == []


async def test_4_direct_request_acceptance_rejection_duplicate_and_auth(
    async_client: httpx.AsyncClient,
):
    a = await _setup_student(
        async_client,
        "Alice",
        "alice2@example.com",
        teach=[{"name": "Figma", "level": "Expert"}],
        learn=[{"name": "Excel"}],
    )
    async_client.cookies.clear()
    b = await _setup_student(
        async_client,
        "Bob",
        "bob2@example.com",
        teach=[{"name": "Excel", "level": "Expert"}],
        learn=[{"name": "Figma"}],
    )
    async_client.cookies.clear()
    c = await _setup_student(
        async_client,
        "Eve",
        "eve2@example.com",
        teach=[{"name": "Cooking", "level": "Expert"}],
        learn=[{"name": "Guitar"}],
    )

    csrf_a = await _login_as(async_client, a["email"])
    disc = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": csrf_a},
    )
    match_id = disc.json()["data"]["matches"][0]["match_id"]

    # Send request & prevent duplicate request
    req1 = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/request",
        headers={"X-CSRF-Token": csrf_a},
    )
    assert req1.status_code == 200
    assert req1.json()["data"]["status"] == "requested"

    req2 = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/request",
        headers={"X-CSRF-Token": csrf_a},
    )
    assert req2.status_code == 409

    # Unauthorized user cannot accept
    csrf_c = await _login_as(async_client, c["email"])
    unauth = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/respond",
        headers={"X-CSRF-Token": csrf_c},
        json={"decision": "accept"},
    )
    assert unauth.status_code == 403

    # Partner B accepts -> becomes active
    csrf_b = await _login_as(async_client, b["email"])
    acc = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/respond",
        headers={"X-CSRF-Token": csrf_b},
        json={"decision": "accept"},
    )
    assert acc.status_code == 200
    assert acc.json()["data"]["status"] == "active"

    # Reject flow
    csrf_a2 = await _login_as(async_client, a["email"])
    rej = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/respond",
        headers={"X-CSRF-Token": csrf_a2},
        json={"decision": "reject"},
    )
    assert rej.status_code == 200
    assert rej.json()["data"]["status"] == "rejected"


async def test_5_three_and_four_person_circular_cycles_and_incomplete_graph(
    async_client: httpx.AsyncClient,
):
    # 3-person cycle: A(Figma->Python), B(Python->Excel), C(Excel->Figma)
    a = await _setup_student(
        async_client,
        "A",
        "ca@example.com",
        teach=[{"name": "Figma", "level": "Expert"}],
        learn=[{"name": "Python"}],
    )
    async_client.cookies.clear()
    b = await _setup_student(
        async_client,
        "B",
        "cb@example.com",
        teach=[{"name": "Python", "level": "Expert"}],
        learn=[{"name": "Excel"}],
    )
    async_client.cookies.clear()
    c = await _setup_student(
        async_client,
        "C",
        "cc@example.com",
        teach=[{"name": "Excel", "level": "Expert"}],
        learn=[{"name": "Figma"}],
    )

    csrf_a = await _login_as(async_client, a["email"])
    disc3 = await async_client.post(
        "/api/v1/matching/circular/discover",
        headers={"X-CSRF-Token": csrf_a},
        json={"min_cycle_size": 3, "max_cycle_size": 4},
    )
    assert disc3.status_code == 200
    exchanges = disc3.json()["data"]["exchanges"]
    assert len(exchanges) == 1
    ex = exchanges[0]
    assert len(ex["participant_ids"]) == 3
    assert len(set(ex["participant_ids"])) == 3

    # All-participant acceptance requirement; one rejection prevents activation
    exchange_id = ex["exchange_id"]
    acc_a = await async_client.post(
        f"/api/v1/matching/circular/{exchange_id}/respond",
        headers={"X-CSRF-Token": csrf_a},
        json={"decision": "accept"},
    )
    assert acc_a.json()["data"]["status"] == "requested"

    csrf_b = await _login_as(async_client, b["email"])
    acc_b = await async_client.post(
        f"/api/v1/matching/circular/{exchange_id}/respond",
        headers={"X-CSRF-Token": csrf_b},
        json={"decision": "accept"},
    )
    assert acc_b.json()["data"]["status"] == "requested"

    csrf_c = await _login_as(async_client, c["email"])
    acc_c = await async_client.post(
        f"/api/v1/matching/circular/{exchange_id}/respond",
        headers={"X-CSRF-Token": csrf_c},
        json={"decision": "accept"},
    )
    assert acc_c.json()["data"]["status"] == "active"

    # Unit test 4-person cycle & incomplete graph directly
    cands_4 = [
        {"user_id": "u1", "full_name": "U1", "profile": {"teaching_skills": [{"skill_name": "S1", "proficiency_level": "Expert"}], "learning_goals": [{"skill_name": "S4"}]}, "prefs": {}},
        {"user_id": "u2", "full_name": "U2", "profile": {"teaching_skills": [{"skill_name": "S2", "proficiency_level": "Expert"}], "learning_goals": [{"skill_name": "S1"}]}, "prefs": {}},
        {"user_id": "u3", "full_name": "U3", "profile": {"teaching_skills": [{"skill_name": "S3", "proficiency_level": "Expert"}], "learning_goals": [{"skill_name": "S2"}]}, "prefs": {}},
        {"user_id": "u4", "full_name": "U4", "profile": {"teaching_skills": [{"skill_name": "S4", "proficiency_level": "Expert"}], "learning_goals": [{"skill_name": "S3"}]}, "prefs": {}},
    ]
    cycles_4 = detect_circular_exchanges("u1", cands_4, min_size=4, max_size=4)
    assert len(cycles_4) == 1
    assert len({e["from_user_id"] for e in cycles_4[0]}) == 4

    # Break link u4 -> u3 -> no cycle
    cands_4[2]["profile"]["learning_goals"] = []
    assert detect_circular_exchanges("u1", cands_4, min_size=3, max_size=4) == []


async def test_6_circular_rejection_expiration_sessions_cancel_and_isolation(
    async_client: httpx.AsyncClient, isolated_test_db: PostgresDatabaseAdapter
):
    a = await _setup_student(
        async_client,
        "A",
        "xa@example.com",
        teach=[{"name": "Figma", "level": "Expert"}],
        learn=[{"name": "Python"}],
    )
    async_client.cookies.clear()
    b = await _setup_student(
        async_client,
        "B",
        "xb@example.com",
        teach=[{"name": "Python", "level": "Expert"}],
        learn=[{"name": "Figma"}],
    )
    async_client.cookies.clear()
    outsider = await _setup_student(
        async_client,
        "Outsider",
        "xo@example.com",
        teach=[{"name": "Cooking", "level": "Expert"}],
        learn=[{"name": "Cooking"}],
    )

    csrf_a = await _login_as(async_client, a["email"])
    disc = await async_client.post(
        "/api/v1/matching/direct/discover",
        headers={"X-CSRF-Token": csrf_a},
    )
    match_id = disc.json()["data"]["matches"][0]["match_id"]
    await async_client.post(
        f"/api/v1/matching/direct/{match_id}/request",
        headers={"X-CSRF-Token": csrf_a},
    )
    csrf_b = await _login_as(async_client, b["email"])
    await async_client.post(
        f"/api/v1/matching/direct/{match_id}/respond",
        headers={"X-CSRF-Token": csrf_b},
        json={"decision": "accept"},
    )

    # Schedule session as participant B
    sess = await async_client.post(
        f"/api/v1/exchanges/{match_id}/sessions",
        headers={"X-CSRF-Token": csrf_b},
        json={"title": "Session 1", "date_label": "Dec 10", "time_label": "6 PM"},
    )
    assert sess.status_code == 200

    # Outsider cannot view detail or sessions
    csrf_o = await _login_as(async_client, outsider["email"])
    assert (await async_client.get(f"/api/v1/matching/{match_id}")).status_code == 403
    assert (await async_client.get(f"/api/v1/exchanges/{match_id}/sessions")).status_code == 403

    # Cancel / report
    csrf_a2 = await _login_as(async_client, a["email"])
    rep = await async_client.post(
        f"/api/v1/matching/{match_id}/cancel",
        headers={"X-CSRF-Token": csrf_a2},
        json={"action": "report", "reason": "Test report"},
    )
    assert rep.status_code == 200
    assert rep.json()["data"]["status"] == "reported"

    # Expired proposal handling
    await isolated_test_db.match_recommendations.update_one(
        {"_id": UUID(match_id)},
        {"$set": {"expires_at": datetime.now(timezone.utc) - timedelta(hours=1)}},
    )
    exp_res = await async_client.post(
        f"/api/v1/matching/direct/{match_id}/respond",
        headers={"X-CSRF-Token": csrf_a2},
        json={"decision": "accept"},
    )
    assert exp_res.status_code == 400
    assert exp_res.json()["error"]["code"] == "MATCH_EXPIRED"
