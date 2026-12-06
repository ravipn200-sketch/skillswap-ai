from typing import Any, Dict, List
from app.models.skill import normalize_skill_name


def build_direct_explanations(
    offered_skill: str,
    requested_skill: str,
    partner_name: str,
    meta: Dict[str, Any],
    breakdown: Dict[str, float],
) -> List[str]:
    reasons = [
        f"Reciprocal fit: You can teach {offered_skill} while {partner_name} can teach {requested_skill}.",
        f"Proficiency suitability scored {breakdown['proficiency_score']}%.",
    ]
    if meta.get("shared_days"):
        reasons.append(f"Shared availability on {', '.join(meta['shared_days'])}.")
    if meta.get("shared_languages"):
        reasons.append(f"Common language(s): {', '.join(meta['shared_languages'])}.")
    if meta.get("shared_formats"):
        reasons.append(f"Matching learning format(s): {', '.join(meta['shared_formats'])}.")
    return reasons


def build_cycle_explanations(edges: List[Dict[str, Any]], score: float) -> List[str]:
    steps = [
        f"{e['from_user_name']} teaches {e['skill_name']} to {e['to_user_name']}"
        for e in edges
    ]
    return [
        f"{len(edges)}-person closed skill loop with {score}% overall compatibility.",
        "Exchange flow: " + " → ".join(steps) + ".",
    ]


def build_alternative_suggestions(
    user_profile: Dict[str, Any],
    user_prefs: Dict[str, Any],
    all_skills: List[Dict[str, Any]],
    other_candidates: List[Dict[str, Any]],
    published_courses: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Mode C: Explain missing requirements and suggest related skills, teachers, and courses."""
    missing: List[str] = []
    improvements: List[str] = []

    teaching = user_profile.get("teaching_skills", [])
    learning = user_profile.get("learning_goals", [])

    if not learning:
        missing.append("No learning goals added yet.")
        improvements.append("Add at least one skill you want to learn in your profile.")
    if not teaching:
        missing.append("No teaching skills listed (required for reciprocal or circular swaps).")
        improvements.append("Add a skill you can teach—or explore independent courses below.")
    if not user_prefs.get("available_days"):
        improvements.append("Set your available days in Exchange Preferences to unlock more matches.")
    if not user_prefs.get("preferred_languages"):
        improvements.append("Add preferred languages to improve compatibility accuracy.")

    wanted_keys = {normalize_skill_name(g.get("skill_name", "")) for g in learning}
    wanted_cats = set()
    for sk in all_skills:
        if sk.get("normalized_name") in wanted_keys:
            wanted_cats.add(sk.get("category"))

    related_skills = [
        {
            "skill_id": str(sk["_id"]),
            "name": sk["name"],
            "category": sk.get("category", ""),
        }
        for sk in all_skills
        if sk.get("normalized_name") not in wanted_keys
        and (not wanted_cats or sk.get("category") in wanted_cats)
    ][:4]

    alt_teachers: List[Dict[str, Any]] = []
    for cand in other_candidates:
        cand_teach = {
            normalize_skill_name(s.get("skill_name", "")): s["skill_name"]
            for s in cand["profile"].get("teaching_skills", [])
        }
        if wanted_keys.intersection(set(cand_teach.keys())):
            alt_teachers.append(
                {
                    "user_id": cand["user_id"],
                    "full_name": cand["full_name"],
                    "teaching_skills": [s["skill_name"] for s in cand["profile"].get("teaching_skills", [])],
                    "learning_goals": [g["skill_name"] for g in cand["profile"].get("learning_goals", [])],
                    "languages": cand["prefs"].get("preferred_languages", []),
                    "availability_days": cand["prefs"].get("available_days", []),
                }
            )

    rec_courses = [
        {
            "course_id": str(c["_id"]),
            "title": c.get("title", ""),
            "category": c.get("category", ""),
            "instructor_name": c.get("instructor_name", ""),
        }
        for c in published_courses
        if normalize_skill_name(c.get("skill_name", "")) in wanted_keys
        or c.get("category") in wanted_cats
    ][:4]

    if not missing and learning:
        missing.append("No exact reciprocal or circular partner matched your current filters yet.")

    return {
        "missing_requirements": missing,
        "profile_improvements": improvements,
        "related_skills": related_skills,
        "alternative_teachers": alt_teachers[:4],
        "recommended_courses": rec_courses,
    }
