from typing import Any, Callable, Dict, List, Set
from fastapi import Depends, status

from app.core.exceptions import AppException
from app.routes.auth import get_current_user

ADMIN_PORTAL_ROLES: Set[str] = {"moderator", "admin", "super_admin"}
ALL_ROLES: Set[str] = {"student", "learner", "instructor", "moderator", "admin", "super_admin"}

_MODERATOR_PERMS: Set[str] = {
    "admin.overview",
    "users.read",
    "skills.review",
    "courses.review",
    "communities.moderate",
    "reports.review",
    "analytics.read",
}

_ADMIN_PERMS: Set[str] = _MODERATOR_PERMS | {
    "users.suspend",
    "users.restore",
    "users.sessions_revoke",
    "certificates.revoke",
    "mentorship.read",
    "exchanges.read",
    "ai_usage.read",
    "audit.read",
}

_SUPER_ADMIN_PERMS: Set[str] = _ADMIN_PERMS | {
    "admins.manage",
    "users.role_change",
    "ai_usage.configure",
}

ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    "student": set(),
    "learner": set(),
    "instructor": set(),
    "moderator": _MODERATOR_PERMS,
    "admin": _ADMIN_PERMS,
    "super_admin": _SUPER_ADMIN_PERMS,
}


def get_user_permissions(user: Dict[str, Any]) -> List[str]:
    role = (user or {}).get("role", "learner")
    return sorted(ROLE_PERMISSIONS.get(role, set()))


async def require_admin_access(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    role = current_user.get("role", "learner")
    if role not in ADMIN_PORTAL_ROLES:
        raise AppException(
            message="Administrative access is required.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ADMIN_ACCESS_REQUIRED",
        )
    return current_user


def require_permission(permission: str) -> Callable:
    async def _dependency(
        current_user: Dict[str, Any] = Depends(require_admin_access),
    ) -> Dict[str, Any]:
        perms = set(get_user_permissions(current_user))
        if permission not in perms:
            raise AppException(
                message=f"Missing required permission: {permission}",
                status_code=status.HTTP_403_FORBIDDEN,
                error_code="INSUFFICIENT_PERMISSIONS",
            )
        return current_user

    return _dependency
