from typing import Any, Dict, List, Optional, Set, Tuple
from app.models.skill import normalize_skill_name
from app.schemas.matching_schemas import MatchWeights

PROFICIENCY_RANK: Dict[str, int] = {
    "beginner": 1,
    "intermediate": 2,
    "advanced": 3,
    "expert": 4,
}


def proficiency_rank(level: Optional[str]) -> int:
    return PROFICIENCY_RANK.get((level or "beginner").strip().lower(), 1)


def proficiency_suits(
    teacher_level: str,
    target_level: str = "Intermediate",
    min_required_level: str = "Beginner",
) -> Tuple[bool, float]:
    """Check whether teacher proficiency meets minimum requirements and score 0-100."""
    t_rank = proficiency_rank(teacher_level)
    m_rank = proficiency_rank(min_required_level)
    g_rank = proficiency_rank(target_level)

    if t_rank < m_rank:
        return False, 0.0
    if t_rank >= g_rank:
        return True, 100.0
    if t_rank == g_rank - 1:
        return True, 75.0
    return True, 55.0


def _overlap_score(set_a: Set[str], set_b: Set[str], neutral_if_missing: float = 60.0) -> float:
    if not set_a or not set_b:
        return neutral_if_missing
    intersection = set_a.intersection(set_b)
    if not intersection:
        return 0.0
    union = set_a.union(set_b)
    return round((len(intersection) / len(union)) * 100.0, 1)


def availability_score(pref_a: Dict[str, Any], pref_b: Dict[str, Any]) -> Tuple[float, List[str]]:
    days_a = {d.strip().lower() for d in pref_a.get("available_days", []) if d.strip()}
    days_b = {d.strip().lower() for d in pref_b.get("available_days", []) if d.strip()}
    slots_a = {s.strip().lower() for s in pref_a.get("available_time_slots", []) if s.strip()}
    slots_b = {s.strip().lower() for s in pref_b.get("available_time_slots", []) if s.strip()}

    day_score = _overlap_score(days_a, days_b, neutral_if_missing=65.0)
    slot_score = _overlap_score(slots_a, slots_b, neutral_if_missing=70.0)
    shared_days = sorted(d.title() for d in days_a.intersection(days_b))

    if days_a and days_b and not shared_days:
        return 0.0, []
    return round((day_score * 0.65) + (slot_score * 0.35), 1), shared_days


def language_score(pref_a: Dict[str, Any], pref_b: Dict[str, Any]) -> Tuple[float, List[str]]:
    langs_a = {l.strip().lower() for l in pref_a.get("preferred_languages", []) if l.strip()}
    langs_b = {l.strip().lower() for l in pref_b.get("preferred_languages", []) if l.strip()}
    shared = sorted(l.title() for l in langs_a.intersection(langs_b))
    if langs_a and langs_b and not shared:
        return 0.0, []
    return _overlap_score(langs_a, langs_b, neutral_if_missing=65.0), shared


def format_score(pref_a: Dict[str, Any], pref_b: Dict[str, Any]) -> Tuple[float, List[str]]:
    fmt_a = {f.strip().lower() for f in pref_a.get("preferred_learning_formats", []) if f.strip()}
    fmt_b = {f.strip().lower() for f in pref_b.get("preferred_learning_formats", []) if f.strip()}
    shared = sorted(f for f in fmt_a.intersection(fmt_b))
    return _overlap_score(fmt_a, fmt_b, neutral_if_missing=65.0), shared


def reliability_score_from_feedback(ratings: List[int]) -> float:
    """Compute 0-100 reliability score from real feedback, or neutral 70.0 for new users."""
    if not ratings:
        return 70.0
    avg = sum(ratings) / len(ratings)
    return round((avg / 5.0) * 100.0, 1)


def compute_direct_compatibility(
    prof_score_ab: float,
    prof_score_ba: float,
    pref_a: Dict[str, Any],
    pref_b: Dict[str, Any],
    ratings_b: List[int],
    weights: Optional[MatchWeights] = None,
) -> Tuple[float, Dict[str, float], Dict[str, Any]]:
    """Calculate C = 0.40S + 0.20P + 0.15T + 0.10L + 0.10M + 0.05R."""
    w = weights or MatchWeights()
    s_score = 100.0
    p_score = round((prof_score_ab + prof_score_ba) / 2.0, 1)
    t_score, shared_days = availability_score(pref_a, pref_b)
    l_score, shared_langs = language_score(pref_a, pref_b)
    m_score, shared_formats = format_score(pref_a, pref_b)
    r_score = reliability_score_from_feedback(ratings_b)

    total = round(
        w.skill * s_score
        + w.proficiency * p_score
        + w.availability * t_score
        + w.language * l_score
        + w.learning_format * m_score
        + w.reliability * r_score,
        1,
    )
    breakdown = {
        "skill_score": s_score,
        "proficiency_score": p_score,
        "availability_score": t_score,
        "language_score": l_score,
        "format_score": m_score,
        "reliability_score": r_score,
    }
    meta = {
        "shared_days": shared_days,
        "shared_languages": shared_langs,
        "shared_formats": shared_formats,
    }
    return total, breakdown, meta


def find_reciprocal_skill_pair(
    profile_a: Dict[str, Any],
    pref_a: Dict[str, Any],
    profile_b: Dict[str, Any],
    pref_b: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """
    Determine if A can teach a skill B wants AND B can teach a skill A wants,
    respecting proficiency suitability in both directions.
    """
    a_teach = {
        normalize_skill_name(s.get("skill_name", "")): s
        for s in profile_a.get("teaching_skills", [])
        if s.get("skill_name")
    }
    a_learn = {
        normalize_skill_name(g.get("skill_name", "")): g
        for g in profile_a.get("learning_goals", [])
        if g.get("skill_name")
    }
    b_teach = {
        normalize_skill_name(s.get("skill_name", "")): s
        for s in profile_b.get("teaching_skills", [])
        if s.get("skill_name")
    }
    b_learn = {
        normalize_skill_name(g.get("skill_name", "")): g
        for g in profile_b.get("learning_goals", [])
        if g.get("skill_name")
    }

    a_to_b_keys = set(a_teach.keys()).intersection(set(b_learn.keys()))
    b_to_a_keys = set(b_teach.keys()).intersection(set(a_learn.keys()))
    if not a_to_b_keys or not b_to_a_keys:
        return None

    best_pair: Optional[Dict[str, Any]] = None
    for k_ab in a_to_b_keys:
        ok_ab, score_ab = proficiency_suits(
            a_teach[k_ab].get("proficiency_level", "Beginner"),
            b_learn[k_ab].get("target_proficiency", "Intermediate"),
            pref_b.get("minimum_proficiency", "Beginner"),
        )
        if not ok_ab:
            continue
        for k_ba in b_to_a_keys:
            ok_ba, score_ba = proficiency_suits(
                b_teach[k_ba].get("proficiency_level", "Beginner"),
                a_learn[k_ba].get("target_proficiency", "Intermediate"),
                pref_a.get("minimum_proficiency", "Beginner"),
            )
            if not ok_ba:
                continue
            avg_p = score_ab + score_ba
            if best_pair is None or avg_p > best_pair["avg_p"]:
                best_pair = {
                    "offered_by_a": a_teach[k_ab]["skill_name"],
                    "requested_by_a": b_teach[k_ba]["skill_name"],
                    "score_ab": score_ab,
                    "score_ba": score_ba,
                    "avg_p": avg_p,
                }
    return best_pair
