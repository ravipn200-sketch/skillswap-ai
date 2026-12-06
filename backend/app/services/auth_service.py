from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import jwt
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status
from app.db.repositories import DuplicateRecordError

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.user import build_user_document, serialize_user
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.services.database_service import DatabaseService
from app.services.email_service import send_password_reset_email


async def register_user(payload: RegisterRequest) -> Dict[str, Any]:
    """Register a new user in MongoDB with Argon2 hashing and issue a session token."""
    db = DatabaseService.get_db()
    email = payload.email.strip().lower()

    existing = await db.users.find_one({"email": email})
    if existing:
        raise AppException(
            message="An account with this email already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="EMAIL_ALREADY_EXISTS",
        )

    user_doc = build_user_document(
        full_name=payload.full_name,
        email=email,
        password_hash=hash_password(payload.password),
        role="learner",
    )

    try:
        result = await db.users.insert_one(user_doc)
    except DuplicateRecordError as exc:
        raise AppException(
            message="An account with this email already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="EMAIL_ALREADY_EXISTS",
        ) from exc

    user_doc["_id"] = result.inserted_id
    user_out = serialize_user(user_doc)
    token_bundle = create_access_token(
        subject=user_out["id"],
        extra_claims={"email": user_out["email"], "role": user_out["role"]},
    )
    return {
        "user": user_out,
        "token": token_bundle["token"],
    }


async def authenticate_user(payload: LoginRequest) -> Dict[str, Any]:
    """Authenticate an existing user by email and Argon2 password verification."""
    db = DatabaseService.get_db()
    email = payload.email.strip().lower()

    user_doc = await db.users.find_one({"email": email})
    if not user_doc or not verify_password(payload.password, user_doc.get("password_hash", "")):
        raise AppException(
            message="Invalid email or password.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_CREDENTIALS",
        )

    account_status = user_doc.get("account_status", "active")
    if account_status in ("suspended", "deleted"):
        raise AppException(
            message=f"Your account is currently {account_status}.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ACCOUNT_DISABLED",
        )

    user_out = serialize_user(user_doc)
    token_bundle = create_access_token(
        subject=user_out["id"],
        extra_claims={"email": user_out["email"], "role": user_out["role"]},
    )
    return {
        "user": user_out,
        "token": token_bundle["token"],
    }


async def validate_token_and_get_user(token: str) -> Dict[str, Any]:
    """Validate JWT signature, expiration, revocation status, and resolve the user."""
    db = DatabaseService.get_db()
    try:
        claims = decode_access_token(token)
        user_id = claims.get("sub")
        jti = claims.get("jti")
        if not user_id or not jti or not is_valid_uuid(user_id):
            raise ValueError("Invalid token claims")
    except (jwt.PyJWTError, ValueError) as exc:
        raise AppException(
            message="Invalid or expired authentication token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_TOKEN",
        ) from exc

    revoked = await db.revoked_tokens.find_one({"jti": jti})
    if revoked:
        raise AppException(
            message="This session has been signed out.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="TOKEN_REVOKED",
        )

    user_doc = await db.users.find_one({"_id": parse_uuid(user_id)})
    if not user_doc:
        raise AppException(
            message="User account not found.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="USER_NOT_FOUND",
        )

    account_status = user_doc.get("account_status", "active")
    if account_status in ("suspended", "deleted"):
        raise AppException(
            message=f"This account is {account_status}.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ACCOUNT_DISABLED",
        )

    tokens_valid_after = user_doc.get("tokens_valid_after")
    if tokens_valid_after and claims.get("iat"):
        iat_val = claims["iat"]
        iat_dt = (
            datetime.fromtimestamp(iat_val, tz=timezone.utc)
            if isinstance(iat_val, (int, float))
            else iat_val
        )
        if iat_dt < tokens_valid_after:
            raise AppException(
                message="Session has been revoked. Please sign in again.",
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="SESSION_REVOKED",
            )

    return {
        "user": serialize_user(user_doc),
        "claims": claims,
    }


async def revoke_token(token: str) -> None:
    """Revoke a valid JWT by recording its jti until natural expiration."""
    db = DatabaseService.get_db()
    try:
        claims = decode_access_token(token)
    except jwt.PyJWTError:
        return

    jti = claims.get("jti")
    exp = claims.get("exp")
    if not jti or not exp:
        return

    expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
    await db.revoked_tokens.update_one(
        {"jti": jti},
        {
            "$setOnInsert": {
                "jti": jti,
                "expires_at": expires_at,
                "revoked_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )


async def request_password_reset(payload: ForgotPasswordRequest) -> None:
    """
    Create an expiring, single-use password reset token if the email is registered.
    Always completes without revealing account existence.
    """
    db = DatabaseService.get_db()
    settings = get_settings()
    email = payload.email.strip().lower()

    user_doc = await db.users.find_one({"email": email})
    if not user_doc:
        return

    raw_token = generate_opaque_token(32)
    token_digest = hash_token(raw_token)
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)

    await db.password_resets.delete_many({"user_id": user_doc["_id"], "used": False})
    await db.password_resets.insert_one(
        {
            "user_id": user_doc["_id"],
            "token_hash": token_digest,
            "used": False,
            "expires_at": expires_at,
            "created_at": now,
        }
    )

    send_password_reset_email(email, raw_token)


async def reset_password(payload: ResetPasswordRequest) -> None:
    """Validate single-use reset token, update Argon2 password hash, and mark token used."""
    db = DatabaseService.get_db()
    token_digest = hash_token(payload.token)
    now = datetime.now(timezone.utc)

    reset_doc = await db.password_resets.find_one({"token_hash": token_digest})
    if not reset_doc or reset_doc.get("used", False):
        raise AppException(
            message="Invalid or already used password reset token.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_RESET_TOKEN",
        )

    expires_at = reset_doc.get("expires_at")
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not expires_at or expires_at <= now:
        raise AppException(
            message="Password reset token has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="EXPIRED_RESET_TOKEN",
        )

    new_hash = hash_password(payload.new_password)
    update_result = await db.users.update_one(
        {"_id": reset_doc["user_id"]},
        {
            "$set": {
                "password_hash": new_hash,
                "updated_at": now,
            }
        },
    )
    if update_result.matched_count == 0:
        raise AppException(
            message="User account not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="USER_NOT_FOUND",
        )

    await db.password_resets.update_one(
        {"_id": reset_doc["_id"]},
        {"$set": {"used": True, "used_at": now}},
    )
