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


async def test_1_authenticated_profile_retrieval(async_client: httpx.AsyncClient):
    unauth = await async_client.get("/api/v1/profile")
    assert unauth.status_code == 401

    session = await _register_user(async_client, "Ananya Rao", "ananya@example.com")
    res = await async_client.get("/api/v1/profile")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["user_id"] == session["user"]["id"]
    assert data["full_name"] == "Ananya Rao"
    assert data["onboarding_completed"] is False


async def test_2_profile_update(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Kiran Das", "kiran@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "biography": "Curious full-stack learner.",
            "country": "India",
            "city": "Bengaluru",
            "education": "B.Tech CS",
            "profession": "Developer",
        },
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["biography"] == "Curious full-stack learner."
    assert data["country"] == "India"
    assert data["city"] == "Bengaluru"


async def test_3_saving_multiple_teaching_skills_with_dedup(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Teach User", "teach@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "teaching_skills": [
                {
                    "skill_name": "Python Programming",
                    "category": "Technology",
                    "description": "FastAPI & async",
                    "proficiency_level": "Expert",
                    "teaching_experience": "3 years",
                    "willing_to_teach_levels": ["Beginner", "Intermediate"],
                },
                {
                    "skill_name": "SQL",
                    "category": "Technology",
                    "description": "Postgres queries",
                    "proficiency_level": "Advanced",
                    "teaching_experience": "2 years",
                    "willing_to_teach_levels": ["Beginner"],
                },
                {
                    "skill_name": "python programming",
                    "category": "Technology",
                    "description": "Duplicate",
                    "proficiency_level": "Beginner",
                    "teaching_experience": "",
                    "willing_to_teach_levels": ["Beginner"],
                },
            ]
        },
    )
    assert res.status_code == 200
    skills = res.json()["data"]["teaching_skills"]
    assert len(skills) == 2
    assert skills[0]["skill_name"] == "Python Programming"
    assert skills[1]["skill_name"] == "SQL"


async def test_4_saving_multiple_learning_goals(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Learn User", "learn@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "learning_goals": [
                {
                    "skill_name": "UI/UX Design",
                    "current_proficiency": "Beginner",
                    "target_proficiency": "Intermediate",
                    "priority": "High",
                    "description": "Design systems",
                    "preferred_duration": "4-8 weeks",
                },
                {
                    "skill_name": "Spanish",
                    "current_proficiency": "Beginner",
                    "target_proficiency": "Intermediate",
                    "priority": "Medium",
                    "description": "Speaking practice",
                    "preferred_duration": "2-3 months",
                },
            ]
        },
    )
    assert res.status_code == 200
    goals = res.json()["data"]["learning_goals"]
    assert len(goals) == 2


async def test_5_saving_custom_interests(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Interest User", "interest@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "interests": ["Technology", "Robotics", "robotics", "Creative Arts"],
        },
    )
    assert res.status_code == 200
    assert res.json()["data"]["interests"] == ["Technology", "Robotics", "Creative Arts"]


async def test_6_saving_language_preferences(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Lang User", "lang@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "languages": [
                {"language": "English", "proficiency": "Fluent"},
                {"language": "Kannada", "proficiency": "Native / Bilingual"},
            ]
        },
    )
    assert res.status_code == 200
    langs = res.json()["data"]["languages"]
    assert len(langs) == 2
    assert langs[1]["language"] == "Kannada"


async def test_7_saving_availability_and_timezone(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Avail User", "avail@example.com")
    bad_tz = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "availability": {
                "days": ["Monday"],
                "time_slots": ["Evening (4 PM - 8 PM)"],
                "timezone": "Invalid/Zone",
                "weekly_hours": 5,
                "session_duration": "60 minutes",
            }
        },
    )
    assert bad_tz.status_code == 422

    ok_tz = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "availability": {
                "days": ["Monday", "Wednesday"],
                "time_slots": ["Evening (4 PM - 8 PM)"],
                "timezone": "Asia/Kolkata",
                "weekly_hours": 6,
                "session_duration": "60 minutes",
            }
        },
    )
    assert ok_tz.status_code == 200
    assert ok_tz.json()["data"]["availability"]["timezone"] == "Asia/Kolkata"


async def test_8_saving_learning_preferences(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Pref User", "pref@example.com")
    res = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "learning_preferences": {
                "formats": ["Online one-to-one", "Mentorship"],
                "experience_preference": "Hands-on projects & code/work reviews",
                "preferred_session_duration": "60 minutes",
                "learning_goals_summary": "Build real apps.",
            }
        },
    )
    assert res.status_code == 200
    prefs = res.json()["data"]["learning_preferences"]
    assert prefs["formats"] == ["Online one-to-one", "Mentorship"]


async def test_9_onboarding_status(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Status User", "status@example.com")
    res = await async_client.get("/api/v1/profile/onboarding-status")
    assert res.status_code == 200
    assert res.json()["data"] == {
        "user_id": session["user"]["id"],
        "onboarding_completed": False,
        "current_step": 1,
    }


async def test_10_incomplete_onboarding_restoration(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Resume User", "resume@example.com")
    await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"biography": "Saved step 3", "country": "India", "current_step": 3},
    )
    await async_client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": session["csrf"]},
    )

    login_res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "resume@example.com", "password": STRONG_PW},
    )
    assert login_res.status_code == 200

    resumed = await async_client.get("/api/v1/profile")
    assert resumed.status_code == 200
    assert resumed.json()["data"]["current_step"] == 3
    assert resumed.json()["data"]["biography"] == "Saved step 3"
    assert resumed.json()["data"]["onboarding_completed"] is False


async def test_11_onboarding_completion(async_client: httpx.AsyncClient):
    session = await _register_user(async_client, "Rohan Verma", "rohan@example.com")

    incomplete = await async_client.put(
        "/api/v1/profile/onboarding",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"country": "India"},
    )
    assert incomplete.status_code == 422
    assert incomplete.json()["error"]["code"] == "ONBOARDING_INCOMPLETE"

    res = await async_client.put(
        "/api/v1/profile/onboarding",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "full_name": "Rohan Verma",
            "biography": "Backend engineer learning design.",
            "country": "India",
            "interests": ["Technology", "Creative Arts"],
            "learning_goals": [
                {
                    "skill_name": "UI/UX Design",
                    "current_proficiency": "Beginner",
                    "target_proficiency": "Intermediate",
                    "priority": "High",
                    "description": "Design systems",
                    "preferred_duration": "4-8 weeks",
                }
            ],
            "languages": [{"language": "English", "proficiency": "Fluent"}],
            "availability": {
                "days": ["Monday", "Saturday"],
                "time_slots": ["Evening (4 PM - 8 PM)"],
                "timezone": "Asia/Kolkata",
                "weekly_hours": 5,
                "session_duration": "60 minutes",
            },
            "learning_preferences": {
                "formats": ["Online one-to-one", "Mentorship"],
                "experience_preference": "Hands-on projects & code/work reviews",
                "preferred_session_duration": "60 minutes",
                "learning_goals_summary": "Portfolio ready.",
            },
        },
    )
    assert res.status_code == 200
    assert res.json()["data"]["onboarding_completed"] is True


async def test_12_cross_user_profile_access_prevention(async_client: httpx.AsyncClient):
    user_a = await _register_user(async_client, "User A", "usera@example.com")
    await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": user_a["csrf"]},
        json={"biography": "User A original bio", "country": "India"},
    )
    async_client.cookies.clear()

    user_b = await _register_user(async_client, "User B", "userb@example.com")
    tamper = await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": user_b["csrf"]},
        json={
            "user_id": user_a["user"]["id"],
            "biography": "User B bio",
            "country": "Canada",
        },
    )
    assert tamper.status_code == 200
    assert tamper.json()["data"]["user_id"] == user_b["user"]["id"]

    async_client.cookies.clear()
    await async_client.post(
        "/api/v1/auth/login",
        json={"email": "usera@example.com", "password": STRONG_PW},
    )
    profile_a = (await async_client.get("/api/v1/profile")).json()["data"]
    assert profile_a["biography"] == "User A original bio"
    assert profile_a["country"] == "India"
