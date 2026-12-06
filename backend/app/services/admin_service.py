from uuid import UUID
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.models.user import serialize_user
from app.schemas.admin_schemas import (
    AdminAIConfigUpdateRequest,
    AdminCommunityStatusRequest,
    AdminCourseApproveRequest,
    AdminCourseRejectRequest,
    AdminReportResolveRequest,
    AdminSkillApproveRequest,
    AdminSkillRejectRequest,
)
from app.services.audit_service import list_admin_audit_logs, record_admin_audit
from app.services.certificate_service import revoke_certificate
from app.services.database_service import DatabaseService
from app.services.notification_service import create_notification
from app.services.platform_settings_service import (
    get_ai_platform_settings,
    update_ai_platform_settings,
)


def _oid(raw: str, label: str = "ID") -> UUID:
    if not is_valid_uuid(raw):
        raise AppException(
            message=f"Invalid {label} format.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=f"INVALID_{label.upper().replace(' ', '_')}",
        )
    return parse_uuid(raw)


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 1000) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def _date_key(val: Any) -> Optional[str]:
    if isinstance(val, datetime):
        dt = val if val.tzinfo else val.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).date().isoformat()
    if isinstance(val, str):
        try:
            dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
            return dt.astimezone(timezone.utc).date().isoformat()
        except ValueError:
            return None
    return None


async def _count_active_super_admins(db: Any) -> int:
    docs = await _find_all(db.users, {"role": "super_admin"}, limit=100)
    return sum(1 for d in docs if d.get("account_status", "active") == "active")


# ---------------------------------------------------------------------------
# 1. Overview & Platform Analytics
# ---------------------------------------------------------------------------


async def get_admin_overview() -> Dict[str, Any]:
    db = DatabaseService.get_db()
    users = await _find_all(db.users, {}, limit=5000)
    courses = await _find_all(db.courses, {}, limit=2000)
    enrollments = await _find_all(db.enrollments, {}, limit=5000)
    skills = await _find_all(db.skills, {}, limit=2000)
    communities = await _find_all(db.communities, {}, limit=1000)
    reports = await _find_all(db.content_reports, {}, limit=2000)
    certificates = await _find_all(db.certificates, {}, limit=2000)
    ai_logs = await _find_all(db.ai_usage_logs, {}, limit=5000)
    recent_audits = await list_admin_audit_logs(limit=10)

    now = datetime.now(timezone.utc)
    week_ago_ts = now.timestamp() - 7 * 86400

    new_registrations = 0
    for u in users:
        ca = u.get("created_at")
        if isinstance(ca, datetime):
            dt = ca if ca.tzinfo else ca.replace(tzinfo=timezone.utc)
            if dt.timestamp() >= week_ago_ts:
                new_registrations += 1

    return {
        "total_users": len(users),
        "active_users": sum(1 for u in users if u.get("account_status", "active") == "active"),
        "new_registrations_7d": new_registrations,
        "published_courses": sum(1 for c in courses if c.get("status") == "published" or c.get("is_published")),
        "pending_course_reviews": sum(1 for c in courses if c.get("status") in ("pending_review", "submitted", "pending")),
        "total_enrollments": len(enrollments),
        "approved_skills": sum(1 for s in skills if s.get("moderation_status", "approved") == "approved"),
        "pending_custom_skills": sum(1 for s in skills if s.get("moderation_status") == "pending"),
        "active_communities": sum(1 for c in communities if c.get("status", "active") == "active"),
        "pending_reports": sum(1 for r in reports if r.get("status") in ("pending", "under_review")),
        "certificates_issued": sum(1 for c in certificates if c.get("status") == "issued"),
        "total_ai_requests": len(ai_logs),
        "recent_activity": recent_audits,
    }


async def get_admin_analytics() -> Dict[str, Any]:
    db = DatabaseService.get_db()
    users = await _find_all(db.users, {}, limit=5000)
    courses = await _find_all(db.courses, {}, limit=2000)
    enrollments = await _find_all(db.enrollments, {}, limit=5000)
    skills = await _find_all(db.skills, {}, limit=2000)
    communities = await _find_all(db.communities, {}, limit=1000)
    posts = await _find_all(db.community_posts, {}, limit=5000)
    reports = await _find_all(db.content_reports, {}, limit=2000)
    certificates = await _find_all(db.certificates, {}, limit=2000)
    ai_logs = await _find_all(db.ai_usage_logs, {}, limit=5000)
    mentorships = await _find_all(db.mentorship_relationships, {}, limit=2000)
    exchanges = await _find_all(db.exchange_sessions, {}, limit=2000)

    reg_by_day: Dict[str, int] = defaultdict(int)
    for u in users:
        dk = _date_key(u.get("created_at"))
        if dk:
            reg_by_day[dk] += 1

    enr_by_day: Dict[str, int] = defaultdict(int)
    for e in enrollments:
        dk = _date_key(e.get("enrolled_at") or e.get("created_at"))
        if dk:
            enr_by_day[dk] += 1

    cat_counts: Dict[str, int] = defaultdict(int)
    for s in skills:
        if s.get("moderation_status", "approved") == "approved":
            cat_counts[s.get("category") or "Other"] += 1

    completed_enrollments = sum(
        1 for e in enrollments if e.get("status") == "completed" or int(e.get("progress_percentage", 0)) == 100
    )

    return {
        "registration_trends": [{"date": k, "count": v} for k, v in sorted(reg_by_day.items())],
        "enrollment_trends": [{"date": k, "count": v} for k, v in sorted(enr_by_day.items())],
        "popular_skill_categories": [
            {"category": k, "count": v}
            for k, v in sorted(cat_counts.items(), key=lambda item: item[1], reverse=True)
        ],
        "course_engagement": {
            "total_courses": len(courses),
            "total_enrollments": len(enrollments),
            "completed_enrollments": completed_enrollments,
            "completion_rate": round((completed_enrollments / len(enrollments)) * 100, 1) if enrollments else 0.0,
        },
        "community_engagement": {
            "total_communities": len(communities),
            "total_posts": len(posts),
        },
        "moderation_workload": {
            "pending": sum(1 for r in reports if r.get("status") == "pending"),
            "under_review": sum(1 for r in reports if r.get("status") == "under_review"),
            "resolved": sum(1 for r in reports if r.get("status") == "resolved"),
            "dismissed": sum(1 for r in reports if r.get("status") == "dismissed"),
        },
        "mentorship_activity": {
            "active_relationships": sum(1 for m in mentorships if m.get("status") == "active"),
            "total_relationships": len(mentorships),
        },
        "skill_exchange_participation": {
            "total_sessions": len(exchanges),
            "completed_sessions": sum(1 for x in exchanges if x.get("status") == "completed"),
        },
        "certificate_issuance": {
            "issued": sum(1 for c in certificates if c.get("status") == "issued"),
            "revoked": sum(1 for c in certificates if c.get("status") == "revoked"),
        },
        "ai_usage": {
            "total_requests": len(ai_logs),
        },
    }


# ---------------------------------------------------------------------------
# 2. User Management
# ---------------------------------------------------------------------------


async def list_admin_users(
    search: Optional[str] = None,
    role: Optional[str] = None,
    account_status: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.users, {}, limit=5000)

    filtered: List[Dict[str, Any]] = []
    q_lower = (search or "").strip().lower()
    for d in docs:
        if role and d.get("role", "learner") != role:
            continue
        if account_status and d.get("account_status", "active") != account_status:
            continue
        if q_lower:
            name = (d.get("full_name") or "").lower()
            email = (d.get("email") or "").lower()
            if q_lower not in name and q_lower not in email:
                continue
        filtered.append(serialize_user(d))

    filtered.sort(
        key=lambda u: str(u.get("created_at") or ""),
        reverse=True,
    )
    total = len(filtered)
    start = (max(1, page) - 1) * limit
    end = start + limit
    return {
        "items": filtered[start:end],
        "total": total,
        "page": page,
        "limit": limit,
    }


async def get_admin_user_detail(user_id: str) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = _oid(user_id, "user ID")
    user_doc = await db.users.find_one({"_id": u_oid})
    if not user_doc:
        raise AppException("User not found.", status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND")

    profile = await db.profiles.find_one({"user_id": u_oid}) or {}
    enrollments = await _find_all(db.enrollments, {"user_id": u_oid}, limit=200)
    memberships = await _find_all(db.community_members, {"user_id": u_oid}, limit=200)
    mod_logs = await _find_all(db.moderation_logs, {"target_id": user_id}, limit=100)

    return {
        "user": serialize_user(user_doc),
        "profile": {
            "country": profile.get("country"),
            "city": profile.get("city"),
            "profession": profile.get("profession"),
            "biography": profile.get("biography"),
            "onboarding_completed": profile.get("onboarding_completed", False),
        },
        "enrollment_summary": {
            "total": len(enrollments),
            "completed": sum(1 for e in enrollments if e.get("status") == "completed"),
        },
        "community_memberships_count": len(memberships),
        "moderation_history": [
            {
                "action": m.get("action"),
                "reason": m.get("reason"),
                "created_at": m.get("created_at").isoformat() if hasattr(m.get("created_at"), "isoformat") else m.get("created_at"),
            }
            for m in mod_logs
        ],
    }


async def suspend_user_account(user_id: str, reason: str, actor: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = _oid(user_id, "user ID")
    target = await db.users.find_one({"_id": u_oid})
    if not target:
        raise AppException("User not found.", status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND")

    target_role = target.get("role", "learner")
    if target_role == "super_admin":
        if actor.get("role") != "super_admin":
            raise AppException(
                "Only a super_admin can suspend another super_admin.",
                status.HTTP_403_FORBIDDEN,
                "SUPER_ADMIN_PROTECTED",
            )
        if await _count_active_super_admins(db) <= 1:
            raise AppException(
                "Cannot suspend the last active super_admin.",
                status.HTTP_400_BAD_REQUEST,
                "LAST_SUPER_ADMIN",
            )

    now = datetime.now(timezone.utc)
    await db.users.update_one(
        {"_id": u_oid},
        {"$set": {"account_status": "suspended", "tokens_valid_after": now, "updated_at": now}},
    )
    updated = await db.users.find_one({"_id": u_oid})
    await record_admin_audit(actor, "user_suspended", "user", user_id, reason=reason)
    return serialize_user(updated)


async def restore_user_account(user_id: str, reason: str, actor: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = _oid(user_id, "user ID")
    target = await db.users.find_one({"_id": u_oid})
    if not target:
        raise AppException("User not found.", status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND")

    now = datetime.now(timezone.utc)
    await db.users.update_one(
        {"_id": u_oid},
        {"$set": {"account_status": "active", "updated_at": now}},
    )
    updated = await db.users.find_one({"_id": u_oid})
    await record_admin_audit(actor, "user_restored", "user", user_id, reason=reason)
    return serialize_user(updated)


async def change_user_role(
    user_id: str,
    new_role: str,
    reason: str,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = _oid(user_id, "user ID")
    target = await db.users.find_one({"_id": u_oid})
    if not target:
        raise AppException("User not found.", status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND")

    old_role = target.get("role", "learner")
    if old_role == "super_admin" and new_role != "super_admin":
        if await _count_active_super_admins(db) <= 1:
            raise AppException(
                "Cannot demote the last active super_admin.",
                status.HTTP_400_BAD_REQUEST,
                "LAST_SUPER_ADMIN",
            )

    now = datetime.now(timezone.utc)
    await db.users.update_one({"_id": u_oid}, {"$set": {"role": new_role, "updated_at": now}})
    updated = await db.users.find_one({"_id": u_oid})
    await record_admin_audit(
        actor,
        "role_changed",
        "user",
        user_id,
        reason=reason,
        metadata={"old_role": old_role, "new_role": new_role},
    )
    return serialize_user(updated)


# ---------------------------------------------------------------------------
# 3. Custom Skill Moderation
# ---------------------------------------------------------------------------


async def list_admin_skills(status_filter: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.skills, {}, limit=1000)
    q = (search or "").strip().lower()
    items: List[Dict[str, Any]] = []
    for d in docs:
        m_status = d.get("moderation_status", "approved")
        if status_filter and m_status != status_filter:
            continue
        if q and q not in (d.get("name") or "").lower() and q not in (d.get("category") or "").lower():
            continue
        ca = d.get("created_at")
        items.append(
            {
                "id": str(d["_id"]),
                "name": d.get("name", ""),
                "normalized_name": d.get("normalized_name", ""),
                "category": d.get("category", "Other"),
                "description": d.get("description", ""),
                "moderation_status": m_status,
                "is_verified": bool(d.get("is_verified", False)),
                "submitted_by": str(d["submitted_by"]) if d.get("submitted_by") else None,
                "canonical_skill_id": str(d["canonical_skill_id"]) if d.get("canonical_skill_id") else None,
                "rejection_reason": d.get("rejection_reason"),
                "created_at": ca.isoformat() if hasattr(ca, "isoformat") else ca,
            }
        )
    return items


async def approve_skill_admin(
    skill_id: str,
    payload: AdminSkillApproveRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    s_oid = _oid(skill_id, "skill ID")
    skill = await db.skills.find_one({"_id": s_oid})
    if not skill:
        raise AppException("Skill not found.", status.HTTP_404_NOT_FOUND, "SKILL_NOT_FOUND")

    updates: Dict[str, Any] = {
        "moderation_status": "approved",
        "is_verified": payload.verified,
        "updated_at": datetime.now(timezone.utc),
    }
    if payload.category:
        updates["category"] = payload.category
    if payload.description is not None:
        updates["description"] = payload.description
    if payload.canonical_skill_id:
        updates["canonical_skill_id"] = payload.canonical_skill_id

    await db.skills.update_one({"_id": s_oid}, {"$set": updates})
    await record_admin_audit(actor, "skill_approved", "skill", skill_id, reason=payload.reason)
    updated = await db.skills.find_one({"_id": s_oid})
    return {
        "id": str(updated["_id"]),
        "name": updated.get("name", ""),
        "moderation_status": updated.get("moderation_status", "approved"),
        "is_verified": updated.get("is_verified", True),
    }


async def reject_skill_admin(
    skill_id: str,
    payload: AdminSkillRejectRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    s_oid = _oid(skill_id, "skill ID")
    skill = await db.skills.find_one({"_id": s_oid})
    if not skill:
        raise AppException("Skill not found.", status.HTTP_404_NOT_FOUND, "SKILL_NOT_FOUND")

    await db.skills.update_one(
        {"_id": s_oid},
        {
            "$set": {
                "moderation_status": "rejected",
                "rejection_reason": payload.reason,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    await record_admin_audit(actor, "skill_rejected", "skill", skill_id, reason=payload.reason)
    updated = await db.skills.find_one({"_id": s_oid})
    return {
        "id": str(updated["_id"]),
        "name": updated.get("name", ""),
        "moderation_status": "rejected",
        "rejection_reason": payload.reason,
    }


# ---------------------------------------------------------------------------
# 4. Course Moderation
# ---------------------------------------------------------------------------


async def list_admin_courses(status_filter: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.courses, {}, limit=1000)
    q = (search or "").strip().lower()
    items: List[Dict[str, Any]] = []
    for d in docs:
        c_status = d.get("status") or ("published" if d.get("is_published") else "draft")
        if status_filter and c_status != status_filter:
            continue
        if q and q not in (d.get("title") or "").lower():
            continue

        inst_name = "Instructor"
        if d.get("instructor_id"):
            inst = await db.users.find_one({"_id": d["instructor_id"]})
            if inst:
                inst_name = inst.get("full_name", inst_name)

        ca = d.get("created_at")
        items.append(
            {
                "id": str(d["_id"]),
                "title": d.get("title", ""),
                "instructor_name": inst_name,
                "category": d.get("category", "General"),
                "status": c_status,
                "description": d.get("description", ""),
                "sections_count": len(d.get("sections", [])),
                "rejection_reason": d.get("rejection_reason"),
                "created_at": ca.isoformat() if hasattr(ca, "isoformat") else ca,
            }
        )
    return items


async def approve_course_admin(
    course_id: str,
    payload: AdminCourseApproveRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException("Course not found.", status.HTTP_404_NOT_FOUND, "COURSE_NOT_FOUND")

    now = datetime.now(timezone.utc)
    await db.courses.update_one(
        {"_id": c_oid},
        {"$set": {"status": "published", "is_published": True, "published_at": now, "updated_at": now}},
    )
    await record_admin_audit(actor, "course_approved", "course", course_id, reason=payload.reason)
    return {"id": course_id, "status": "published", "is_published": True}


async def reject_course_admin(
    course_id: str,
    payload: AdminCourseRejectRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException("Course not found.", status.HTTP_404_NOT_FOUND, "COURSE_NOT_FOUND")

    now = datetime.now(timezone.utc)
    await db.courses.update_one(
        {"_id": c_oid},
        {
            "$set": {
                "status": payload.status_target,
                "is_published": False,
                "rejection_reason": payload.reason,
                "updated_at": now,
            }
        },
    )
    await record_admin_audit(
        actor,
        f"course_{payload.status_target}",
        "course",
        course_id,
        reason=payload.reason,
    )
    return {"id": course_id, "status": payload.status_target, "rejection_reason": payload.reason}


# ---------------------------------------------------------------------------
# 5. Content Moderation & Reports
# ---------------------------------------------------------------------------


async def list_admin_reports(status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.content_reports, {}, limit=1000)
    items: List[Dict[str, Any]] = []
    for d in docs:
        r_status = d.get("status", "pending")
        if status_filter and r_status != status_filter:
            continue
        ca = d.get("created_at")
        items.append(
            {
                "id": str(d["_id"]),
                "target_type": d.get("target_type", ""),
                "target_id": str(d.get("target_id", "")),
                "reason": d.get("reason", ""),
                "details": d.get("details"),
                "reporter_id": str(d.get("reporter_id", "")),
                "status": r_status,
                "assigned_moderator_id": str(d["assigned_moderator_id"]) if d.get("assigned_moderator_id") else None,
                "resolution_notes": d.get("resolution_notes"),
                "action_taken": d.get("action_taken"),
                "created_at": ca.isoformat() if hasattr(ca, "isoformat") else ca,
            }
        )
    return items


async def assign_report_admin(
    report_id: str,
    moderator_id: Optional[str],
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    r_oid = _oid(report_id, "report ID")
    report = await db.content_reports.find_one({"_id": r_oid})
    if not report:
        raise AppException("Report not found.", status.HTTP_404_NOT_FOUND, "REPORT_NOT_FOUND")

    assignee = moderator_id or actor["id"]
    await db.content_reports.update_one(
        {"_id": r_oid},
        {"$set": {"assigned_moderator_id": assignee, "status": "under_review", "updated_at": datetime.now(timezone.utc)}},
    )
    await record_admin_audit(actor, "report_assigned", "report", report_id, metadata={"assigned_to": assignee})
    return {"id": report_id, "status": "under_review", "assigned_moderator_id": assignee}


async def resolve_report_admin(
    report_id: str,
    payload: AdminReportResolveRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    r_oid = _oid(report_id, "report ID")
    report = await db.content_reports.find_one({"_id": r_oid})
    if not report:
        raise AppException("Report not found.", status.HTTP_404_NOT_FOUND, "REPORT_NOT_FOUND")

    now = datetime.now(timezone.utc)
    target_type = report.get("target_type")
    target_id = str(report.get("target_id", ""))

    if payload.action_taken == "remove_content" and is_valid_uuid(target_id):
        t_oid = parse_uuid(target_id)
        if target_type == "post":
            await db.community_posts.update_one({"_id": t_oid}, {"$set": {"is_removed": True, "updated_at": now}})
        elif target_type == "comment":
            await db.community_comments.update_one({"_id": t_oid}, {"$set": {"is_removed": True, "updated_at": now}})
    elif payload.action_taken == "warn_user" and is_valid_uuid(target_id):
        await create_notification(
            user_id=parse_uuid(target_id),
            notification_type="moderation_warning",
            title="Community Guidelines Warning",
            message=payload.resolution_notes,
        )
    elif payload.action_taken == "restrict_user" and is_valid_uuid(target_id):
        await db.users.update_one({"_id": parse_uuid(target_id)}, {"$set": {"account_status": "restricted", "updated_at": now}})
    elif payload.action_taken == "suspend_user" and is_valid_uuid(target_id):
        await suspend_user_account(target_id, payload.resolution_notes, actor)

    await db.content_reports.update_one(
        {"_id": r_oid},
        {
            "$set": {
                "status": payload.status,
                "resolution_notes": payload.resolution_notes,
                "action_taken": payload.action_taken,
                "resolved_by": actor["id"],
                "resolved_at": now,
                "updated_at": now,
            }
        },
    )
    await db.moderation_logs.insert_one(
        {
            "report_id": report_id,
            "target_type": target_type,
            "target_id": target_id,
            "action": payload.action_taken,
            "reason": payload.resolution_notes,
            "moderator_id": actor["id"],
            "created_at": now,
        }
    )
    await record_admin_audit(
        actor,
        "report_resolved",
        "report",
        report_id,
        reason=payload.resolution_notes,
        metadata={"status": payload.status, "action_taken": payload.action_taken},
    )
    return {"id": report_id, "status": payload.status, "action_taken": payload.action_taken}


# ---------------------------------------------------------------------------
# 6. Communities, Mentorship, Exchanges, Certificates & AI Usage
# ---------------------------------------------------------------------------


async def list_admin_communities(search: Optional[str] = None) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.communities, {}, limit=1000)
    q = (search or "").strip().lower()
    items: List[Dict[str, Any]] = []
    for d in docs:
        if q and q not in (d.get("name") or "").lower():
            continue
        members = await _find_all(db.community_members, {"community_id": d["_id"]}, limit=5000)
        items.append(
            {
                "id": str(d["_id"]),
                "name": d.get("name", ""),
                "category": d.get("category", "General"),
                "visibility": d.get("visibility", "public"),
                "status": d.get("status", "active"),
                "member_count": len(members),
            }
        )
    return items


async def update_community_status_admin(
    community_id: str,
    payload: AdminCommunityStatusRequest,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    comm = await db.communities.find_one({"_id": c_oid})
    if not comm:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    await db.communities.update_one(
        {"_id": c_oid},
        {"$set": {"status": payload.status, "updated_at": datetime.now(timezone.utc)}},
    )
    await record_admin_audit(
        actor,
        f"community_{payload.status}",
        "community",
        community_id,
        reason=payload.reason,
    )
    return {"id": community_id, "status": payload.status}


async def get_admin_mentorship_overview() -> Dict[str, Any]:
    db = DatabaseService.get_db()
    requests = await _find_all(db.mentorship_requests, {}, limit=500)
    relationships = await _find_all(db.mentorship_relationships, {}, limit=500)
    sessions = await _find_all(db.learning_sessions, {}, limit=500)
    return {
        "requests_count": len(requests),
        "relationships_count": len(relationships),
        "sessions_count": len(sessions),
        "relationships": [
            {
                "id": str(r["_id"]),
                "mentor_id": str(r.get("mentor_id", "")),
                "learner_id": str(r.get("learner_id", "")),
                "status": r.get("status", "active"),
            }
            for r in relationships[:100]
        ],
    }


async def get_admin_exchanges_overview() -> Dict[str, Any]:
    db = DatabaseService.get_db()
    direct = await _find_all(db.match_recommendations, {}, limit=500)
    groups = await _find_all(db.exchange_groups, {}, limit=500)
    sessions = await _find_all(db.exchange_sessions, {}, limit=500)
    return {
        "direct_matches_count": len(direct),
        "circular_groups_count": len(groups),
        "sessions_count": len(sessions),
        "sessions": [
            {
                "id": str(s["_id"]),
                "exchange_type": s.get("exchange_type", "direct"),
                "status": s.get("status", "scheduled"),
                "participant_ids": [str(p) for p in (s.get("participant_ids") or [])],
            }
            for s in sessions[:100]
        ],
    }


async def list_admin_certificates() -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.certificates, {}, limit=1000)
    docs.sort(key=lambda d: d.get("issued_at") or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return [
        {
            "certificate_id": d.get("certificate_id", ""),
            "verification_code": d.get("verification_code", ""),
            "recipient_name_snapshot": d.get("recipient_name_snapshot", ""),
            "entity_title_snapshot": d.get("entity_title_snapshot", ""),
            "certificate_type": d.get("certificate_type", ""),
            "status": d.get("status", "issued"),
            "issued_at": d.get("issued_at").isoformat() if hasattr(d.get("issued_at"), "isoformat") else d.get("issued_at"),
            "revocation_reason": d.get("revocation_reason"),
        }
        for d in docs
    ]


async def revoke_certificate_admin(certificate_id: str, reason: str, actor: Dict[str, Any]) -> Dict[str, Any]:
    res = await revoke_certificate(certificate_id, reason, actor)
    await record_admin_audit(actor, "certificate_revoked", "certificate", certificate_id, reason=reason)
    return res


async def get_admin_ai_usage() -> Dict[str, Any]:
    db = DatabaseService.get_db()
    ai_cfg = await get_ai_platform_settings()
    logs = await _find_all(db.ai_usage_logs, {}, limit=2000)

    daily_map: Dict[str, int] = defaultdict(int)
    user_map: Dict[str, int] = defaultdict(int)
    failed = 0
    for log in logs:
        dk = _date_key(log.get("created_at"))
        if dk:
            daily_map[dk] += 1
        uid = str(log.get("user_id") or "unknown")
        user_map[uid] += 1
        if log.get("status") == "error" or log.get("error"):
            failed += 1

    return {
        "provider": ai_cfg["provider"],
        "model": ai_cfg["model"],
        "is_configured": ai_cfg["is_configured"],
        "daily_message_limit": ai_cfg["ai_daily_message_limit"],
        "updated_by": ai_cfg.get("updated_by"),
        "updated_at": ai_cfg.get("updated_at"),
        "total_requests": len(logs),
        "failed_requests": failed,
        "daily_usage": [{"date": k, "count": v} for k, v in sorted(daily_map.items())],
        "per_user_usage": [
            {"user_id": k, "requests": v}
            for k, v in sorted(user_map.items(), key=lambda x: x[1], reverse=True)[:50]
        ],
    }


async def update_admin_ai_config(payload: AdminAIConfigUpdateRequest, actor: Dict[str, Any]) -> Dict[str, Any]:
    await update_ai_platform_settings(payload.daily_message_limit, actor)
    await record_admin_audit(
        actor,
        "ai_limit_updated",
        "ai_config",
        "global",
        metadata={"daily_message_limit": payload.daily_message_limit},
    )
    return await get_admin_ai_usage()
