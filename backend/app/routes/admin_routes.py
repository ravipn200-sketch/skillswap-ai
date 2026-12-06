from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query

from app.core.csrf import verify_csrf_if_cookie_auth
from app.schemas.admin_schemas import (
    AdminAIConfigUpdateRequest,
    AdminCommunityStatusRequest,
    AdminCourseApproveRequest,
    AdminCourseRejectRequest,
    AdminReasonRequest,
    AdminReportAssignRequest,
    AdminReportResolveRequest,
    AdminRoleChangeRequest,
    AdminSkillApproveRequest,
    AdminSkillRejectRequest,
)
from app.schemas.common import APIResponse
from app.services.admin_service import (
    approve_course_admin,
    approve_skill_admin,
    assign_report_admin,
    change_user_role,
    get_admin_ai_usage,
    get_admin_analytics,
    get_admin_exchanges_overview,
    get_admin_mentorship_overview,
    get_admin_overview,
    get_admin_user_detail,
    list_admin_certificates,
    list_admin_communities,
    list_admin_courses,
    list_admin_reports,
    list_admin_skills,
    list_admin_users,
    reject_course_admin,
    reject_skill_admin,
    resolve_report_admin,
    restore_user_account,
    revoke_certificate_admin,
    suspend_user_account,
    update_admin_ai_config,
    update_community_status_admin,
)
from app.services.audit_service import list_admin_audit_logs
from app.services.permission_service import (
    get_user_permissions,
    require_admin_access,
    require_permission,
)

router = APIRouter(prefix="/admin", tags=["Admin Portal"])


@router.get("/me", response_model=APIResponse)
async def admin_me_endpoint(
    current_user: Dict[str, Any] = Depends(require_admin_access),
):
    return APIResponse(
        success=True,
        message="Admin session verified.",
        data={
            "user": current_user,
            "permissions": get_user_permissions(current_user),
        },
    )


@router.get("/overview", response_model=APIResponse)
async def admin_overview_endpoint(
    _: Dict[str, Any] = Depends(require_permission("admin.overview")),
):
    data = await get_admin_overview()
    return APIResponse(success=True, message="Admin overview retrieved.", data=data)


@router.get("/analytics", response_model=APIResponse)
async def admin_analytics_endpoint(
    _: Dict[str, Any] = Depends(require_permission("analytics.read")),
):
    data = await get_admin_analytics()
    return APIResponse(success=True, message="Platform analytics retrieved.", data=data)


@router.get("/users", response_model=APIResponse)
async def admin_list_users_endpoint(
    search: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    account_status: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _: Dict[str, Any] = Depends(require_permission("users.read")),
):
    data = await list_admin_users(search=search, role=role, account_status=account_status, page=page, limit=limit)
    return APIResponse(success=True, message="Users retrieved.", data=data)


@router.get("/users/{user_id}", response_model=APIResponse)
async def admin_user_detail_endpoint(
    user_id: str,
    _: Dict[str, Any] = Depends(require_permission("users.read")),
):
    data = await get_admin_user_detail(user_id)
    return APIResponse(success=True, message="User details retrieved.", data=data)


@router.post(
    "/users/{user_id}/suspend",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_suspend_user_endpoint(
    user_id: str,
    payload: AdminReasonRequest,
    actor: Dict[str, Any] = Depends(require_permission("users.suspend")),
):
    data = await suspend_user_account(user_id, payload.reason, actor)
    return APIResponse(success=True, message="User suspended.", data=data)


@router.post(
    "/users/{user_id}/restore",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_restore_user_endpoint(
    user_id: str,
    payload: AdminReasonRequest,
    actor: Dict[str, Any] = Depends(require_permission("users.restore")),
):
    data = await restore_user_account(user_id, payload.reason, actor)
    return APIResponse(success=True, message="User restored.", data=data)


@router.patch(
    "/users/{user_id}/role",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_change_role_endpoint(
    user_id: str,
    payload: AdminRoleChangeRequest,
    actor: Dict[str, Any] = Depends(require_permission("users.role_change")),
):
    data = await change_user_role(user_id, payload.role, payload.reason, actor)
    return APIResponse(success=True, message="User role updated.", data=data)


@router.get("/skills", response_model=APIResponse)
async def admin_list_skills_endpoint(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    _: Dict[str, Any] = Depends(require_permission("skills.review")),
):
    data = await list_admin_skills(status_filter=status_filter, search=search)
    return APIResponse(success=True, message="Skills retrieved.", data=data)


@router.post(
    "/skills/{skill_id}/approve",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_approve_skill_endpoint(
    skill_id: str,
    payload: AdminSkillApproveRequest,
    actor: Dict[str, Any] = Depends(require_permission("skills.review")),
):
    data = await approve_skill_admin(skill_id, payload, actor)
    return APIResponse(success=True, message="Skill approved.", data=data)


@router.post(
    "/skills/{skill_id}/reject",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_reject_skill_endpoint(
    skill_id: str,
    payload: AdminSkillRejectRequest,
    actor: Dict[str, Any] = Depends(require_permission("skills.review")),
):
    data = await reject_skill_admin(skill_id, payload, actor)
    return APIResponse(success=True, message="Skill rejected.", data=data)


@router.get("/courses", response_model=APIResponse)
async def admin_list_courses_endpoint(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    _: Dict[str, Any] = Depends(require_permission("courses.review")),
):
    data = await list_admin_courses(status_filter=status_filter, search=search)
    return APIResponse(success=True, message="Courses retrieved.", data=data)


@router.post(
    "/courses/{course_id}/approve",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_approve_course_endpoint(
    course_id: str,
    payload: AdminCourseApproveRequest,
    actor: Dict[str, Any] = Depends(require_permission("courses.review")),
):
    data = await approve_course_admin(course_id, payload, actor)
    return APIResponse(success=True, message="Course approved and published.", data=data)


@router.post(
    "/courses/{course_id}/reject",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_reject_course_endpoint(
    course_id: str,
    payload: AdminCourseRejectRequest,
    actor: Dict[str, Any] = Depends(require_permission("courses.review")),
):
    data = await reject_course_admin(course_id, payload, actor)
    return APIResponse(success=True, message="Course moderation updated.", data=data)


@router.get("/reports", response_model=APIResponse)
async def admin_list_reports_endpoint(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    _: Dict[str, Any] = Depends(require_permission("reports.review")),
):
    data = await list_admin_reports(status_filter=status_filter)
    return APIResponse(success=True, message="Reports retrieved.", data=data)


@router.post(
    "/reports/{report_id}/assign",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_assign_report_endpoint(
    report_id: str,
    payload: AdminReportAssignRequest,
    actor: Dict[str, Any] = Depends(require_permission("reports.review")),
):
    data = await assign_report_admin(report_id, payload.moderator_id, actor)
    return APIResponse(success=True, message="Report assigned.", data=data)


@router.post(
    "/reports/{report_id}/resolve",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_resolve_report_endpoint(
    report_id: str,
    payload: AdminReportResolveRequest,
    actor: Dict[str, Any] = Depends(require_permission("reports.review")),
):
    data = await resolve_report_admin(report_id, payload, actor)
    return APIResponse(success=True, message="Report resolved.", data=data)


@router.get("/communities", response_model=APIResponse)
async def admin_list_communities_endpoint(
    search: Optional[str] = Query(default=None),
    _: Dict[str, Any] = Depends(require_permission("communities.moderate")),
):
    data = await list_admin_communities(search=search)
    return APIResponse(success=True, message="Communities retrieved.", data=data)


@router.post(
    "/communities/{community_id}/status",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_community_status_endpoint(
    community_id: str,
    payload: AdminCommunityStatusRequest,
    actor: Dict[str, Any] = Depends(require_permission("communities.moderate")),
):
    data = await update_community_status_admin(community_id, payload, actor)
    return APIResponse(success=True, message="Community status updated.", data=data)


@router.get("/mentorship", response_model=APIResponse)
async def admin_mentorship_endpoint(
    _: Dict[str, Any] = Depends(require_permission("mentorship.read")),
):
    data = await get_admin_mentorship_overview()
    return APIResponse(success=True, message="Mentorship oversight retrieved.", data=data)


@router.get("/exchanges", response_model=APIResponse)
async def admin_exchanges_endpoint(
    _: Dict[str, Any] = Depends(require_permission("exchanges.read")),
):
    data = await get_admin_exchanges_overview()
    return APIResponse(success=True, message="Exchanges oversight retrieved.", data=data)


@router.get("/certificates", response_model=APIResponse)
async def admin_certificates_endpoint(
    _: Dict[str, Any] = Depends(require_permission("certificates.revoke")),
):
    data = await list_admin_certificates()
    return APIResponse(success=True, message="Certificates retrieved.", data=data)


@router.post(
    "/certificates/{certificate_id}/revoke",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_revoke_certificate_endpoint(
    certificate_id: str,
    payload: AdminReasonRequest,
    actor: Dict[str, Any] = Depends(require_permission("certificates.revoke")),
):
    data = await revoke_certificate_admin(certificate_id, payload.reason, actor)
    return APIResponse(success=True, message="Certificate revoked.", data=data)


@router.get("/ai-usage", response_model=APIResponse)
async def admin_ai_usage_endpoint(
    _: Dict[str, Any] = Depends(require_permission("ai_usage.read")),
):
    data = await get_admin_ai_usage()
    return APIResponse(success=True, message="AI usage metrics retrieved.", data=data)


@router.patch(
    "/ai-usage/config",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def admin_ai_config_endpoint(
    payload: AdminAIConfigUpdateRequest,
    actor: Dict[str, Any] = Depends(require_permission("ai_usage.configure")),
):
    data = await update_admin_ai_config(payload, actor)
    return APIResponse(success=True, message="AI usage limit updated.", data=data)


@router.get("/audit-logs", response_model=APIResponse)
async def admin_audit_logs_endpoint(
    limit: int = Query(default=100, ge=1, le=500),
    action: Optional[str] = Query(default=None),
    entity_type: Optional[str] = Query(default=None),
    _: Dict[str, Any] = Depends(require_permission("audit.read")),
):
    data = await list_admin_audit_logs(limit=limit, action=action, entity_type=entity_type)
    return APIResponse(success=True, message="Audit logs retrieved.", data=data)
