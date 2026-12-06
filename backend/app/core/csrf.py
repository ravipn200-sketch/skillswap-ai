import secrets
from fastapi import Request, status
from app.core.config import get_settings
from app.core.exceptions import AppException


def verify_csrf_if_cookie_auth(request: Request) -> None:
    """Enforce double-submit CSRF validation when authenticated via HttpOnly cookie."""
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return

    auth_header = request.headers.get("Authorization", "")
    if auth_header.lower().startswith("bearer "):
        return

    settings = get_settings()
    has_auth_cookie = bool(request.cookies.get(settings.AUTH_COOKIE_NAME))
    if not has_auth_cookie:
        return

    csrf_cookie = request.cookies.get(settings.CSRF_COOKIE_NAME, "")
    csrf_header = request.headers.get("X-CSRF-Token", "")

    if not csrf_cookie or not csrf_header or not secrets.compare_digest(csrf_cookie, csrf_header):
        raise AppException(
            message="CSRF validation failed.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="CSRF_VALIDATION_FAILED",
        )
