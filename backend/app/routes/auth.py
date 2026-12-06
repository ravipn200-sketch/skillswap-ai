from typing import Optional
from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_settings
from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.exceptions import AppException
from app.core.rate_limiter import login_rate_limiter, recovery_rate_limiter
from app.core.security import generate_opaque_token
from app.schemas.auth import (
    AuthSessionResponse,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserOut,
)
from app.schemas.common import APIResponse
from app.services.auth_service import (
    authenticate_user,
    register_user,
    request_password_reset,
    reset_password,
    revoke_token,
    validate_token_and_get_user,
)
from app.utils.responses import success_response

router = APIRouter(prefix="/auth", tags=["Authentication"])
bearer_scheme = HTTPBearer(auto_error=False)


def _set_auth_cookies(response: Response, jwt_token: str) -> None:
    settings = get_settings()
    max_age = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    response.set_cookie(
        key=settings.AUTH_COOKIE_NAME,
        value=jwt_token,
        httponly=True,
        secure=settings.is_cookie_secure,
        samesite=settings.COOKIE_SAMESITE,
        max_age=max_age,
        path="/",
    )
    csrf_token = generate_opaque_token(24)
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        secure=settings.is_cookie_secure,
        samesite=settings.COOKIE_SAMESITE,
        max_age=max_age,
        path="/",
    )
    response.headers["X-CSRF-Token"] = csrf_token


def _clear_auth_cookies(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        key=settings.AUTH_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=settings.is_cookie_secure,
        samesite=settings.COOKIE_SAMESITE,
    )
    response.delete_cookie(
        key=settings.CSRF_COOKIE_NAME,
        path="/",
        httponly=False,
        secure=settings.is_cookie_secure,
        samesite=settings.COOKIE_SAMESITE,
    )


def _extract_token(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials],
) -> str:
    settings = get_settings()
    if credentials and credentials.credentials:
        return credentials.credentials
    cookie_token = request.cookies.get(settings.AUTH_COOKIE_NAME)
    if cookie_token:
        return cookie_token
    raise AppException(
        message="Authentication credentials were not provided.",
        status_code=status.HTTP_401_UNAUTHORIZED,
        error_code="NOT_AUTHENTICATED",
    )


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    """Extract and validate JWT from HttpOnly cookie or Authorization Bearer header."""
    token = _extract_token(request, credentials)
    result = await validate_token_and_get_user(token)
    return result["user"]


@router.post(
    "/register",
    response_model=APIResponse[AuthSessionResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register(payload: RegisterRequest, response: Response):
    """Create a new user account and establish an authenticated HttpOnly session."""
    result = await register_user(payload)
    _set_auth_cookies(response, result["token"])
    return success_response(
        data={"user": result["user"]},
        message="Account created successfully",
    )


@router.post(
    "/login",
    response_model=APIResponse[AuthSessionResponse],
    dependencies=[Depends(login_rate_limiter)],
)
async def login(payload: LoginRequest, response: Response):
    """Sign in with email and password and set HttpOnly + CSRF cookies."""
    result = await authenticate_user(payload)
    _set_auth_cookies(response, result["token"])
    return success_response(
        data={"user": result["user"]},
        message="Signed in successfully",
    )


@router.get("/me", response_model=APIResponse[UserOut])
async def read_current_user(current_user: dict = Depends(get_current_user)):
    """Return the currently authenticated user profile."""
    return success_response(data=current_user, message="Authenticated user fetched")


@router.post(
    "/logout",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def logout(
    request: Request,
    response: Response,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    """Revoke the active JWT session and clear authentication cookies."""
    settings = get_settings()
    token = (
        credentials.credentials
        if credentials and credentials.credentials
        else request.cookies.get(settings.AUTH_COOKIE_NAME)
    )
    if token:
        await revoke_token(token)
    _clear_auth_cookies(response)
    return success_response(data=None, message="Signed out successfully")


@router.post(
    "/forgot-password",
    response_model=APIResponse[None],
    dependencies=[Depends(recovery_rate_limiter)],
)
async def forgot_password(payload: ForgotPasswordRequest):
    """Initiate password recovery without revealing whether the email is registered."""
    await request_password_reset(payload)
    return success_response(
        data=None,
        message="If an account with that email exists, a password reset link has been sent.",
    )


@router.post(
    "/reset-password",
    response_model=APIResponse[None],
    dependencies=[Depends(recovery_rate_limiter)],
)
async def reset_password_endpoint(payload: ResetPasswordRequest):
    """Complete password recovery using a valid single-use reset token."""
    await reset_password(payload)
    return success_response(
        data=None,
        message="Your password has been reset successfully. You can now sign in.",
    )
