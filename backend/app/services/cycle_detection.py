from typing import Any, Dict, List, Set, Tuple
from app.models.skill import normalize_skill_name
from app.services.compatibility_service import (
    availability_score,
    language_score,
    proficiency_suits,
)


def build_directed_exchange_graph(
    candidates: List[Dict[str, Any]],
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Build a directed graph where an edge u -> v means user u can teach a skill
    that user v wants to learn, meeting minimum proficiency and compatibility.
    """
    adjacency: Dict[str, List[Dict[str, Any]]] = {c["user_id"]: [] for c in candidates}

    for teacher in candidates:
        t_id = teacher["user_id"]
        t_skills = {
            normalize_skill_name(s.get("skill_name", "")): s
            for s in teacher["profile"].get("teaching_skills", [])
            if s.get("skill_name")
        }
        if not t_skills:
            continue

        for learner in candidates:
            l_id = learner["user_id"]
            if t_id == l_id:
                continue

            avail, _ = availability_score(teacher["prefs"], learner["prefs"])
            lang, _ = language_score(teacher["prefs"], learner["prefs"])
            if avail == 0.0 or lang == 0.0:
                continue

            l_goals = {
                normalize_skill_name(g.get("skill_name", "")): g
                for g in learner["profile"].get("learning_goals", [])
                if g.get("skill_name")
            }

            matching_keys = set(t_skills.keys()).intersection(set(l_goals.keys()))
            for key in matching_keys:
                t_skill = t_skills[key]
                l_goal = l_goals[key]
                ok, p_score = proficiency_suits(
                    t_skill.get("proficiency_level", "Beginner"),
                    l_goal.get("target_proficiency", "Intermediate"),
                    learner["prefs"].get("minimum_proficiency", "Beginner"),
                )
                if not ok:
                    continue

                adjacency[t_id].append(
                    {
                        "from_user_id": t_id,
                        "from_user_name": teacher["full_name"],
                        "to_user_id": l_id,
                        "to_user_name": learner["full_name"],
                        "skill_name": t_skill["skill_name"],
                        "normalized_skill": key,
                        "teacher_proficiency": t_skill.get("proficiency_level", "Intermediate"),
                        "proficiency_score": p_score,
                        "availability_score": avail,
                        "language_score": lang,
                    }
                )
                break  # One best edge per ordered (teacher, learner) pair keeps graph bounded
    return adjacency


def _canonical_cycle_key(node_ids: List[str]) -> Tuple[str, ...]:
    """Rotate cycle so the lexicographically smallest user_id is first for deduplication."""
    min_idx = min(range(len(node_ids)), key=lambda i: node_ids[i])
    rotated = node_ids[min_idx:] + node_ids[:min_idx]
    return tuple(rotated)


def detect_circular_exchanges(
    start_user_id: str,
    candidates: List[Dict[str, Any]],
    min_size: int = 3,
    max_size: int = 6,
    max_cycles: int = 10,
) -> List[List[Dict[str, Any]]]:
    """
    Bounded DFS cycle detection returning simple directed cycles of length
    [min_size, max_size] that include `start_user_id`, with no repeated participants.
    """
    if start_user_id not in {c["user_id"] for c in candidates}:
        return []

    adjacency = build_directed_exchange_graph(candidates)
    found_cycles: List[List[Dict[str, Any]]] = []
    seen_keys: Set[Tuple[str, ...]] = set()

    def dfs(current_id: str, path_nodes: List[str], path_edges: List[Dict[str, Any]]) -> None:
        if len(found_cycles) >= max_cycles:
            return

        for edge in adjacency.get(current_id, []):
            nxt = edge["to_user_id"]
            if nxt == start_user_id:
                cycle_len = len(path_nodes)
                if min_size <= cycle_len <= max_size:
                    key = _canonical_cycle_key(path_nodes)
                    if key not in seen_keys:
                        seen_keys.add(key)
                        found_cycles.append(list(path_edges) + [edge])
                continue

            if nxt in path_nodes or len(path_nodes) >= max_size:
                continue

            path_nodes.append(nxt)
            path_edges.append(edge)
            dfs(nxt, path_nodes, path_edges)
            path_edges.pop()
            path_nodes.pop()

    dfs(start_user_id, [start_user_id], [])
    return found_cycles
