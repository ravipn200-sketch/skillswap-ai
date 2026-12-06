from datetime import datetime, timezone
from typing import Any, Dict

from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.models.profile import build_profile_document, serialize_profile
from app.schemas.profile import ProfileUpdateRequest
from app.services.database_service import DatabaseService


async def get_or_create_profile(user: Dict[str, Any]) -> Dict[str, Any]:
    """Fetch the authenticated user's profile, creating a default record if missing."""
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    doc = await db.profiles.find_one({"user_id": user_oid})
    if not doc:
        doc = build_profile_document(
            user_id=user["id"],
            full_name=user.get("full_name", ""),
            profile_image=user.get("profile_image"),
        )
        result = await db.profiles.insert_one(doc)
        doc["_id"] = result.inserted_id

    return serialize_profile(doc, user=user)


async def update_profile(
    user: Dict[str, Any],
    payload: ProfileUpdateRequest,
    mark_completed: bool = False,
) -> Dict[str, Any]:
    """Update the authenticated user's profile and optionally complete onboarding."""
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    existing = await db.profiles.find_one({"user_id": user_oid})
    if not existing:
        existing = build_profile_document(
            user_id=user["id"],
            full_name=user.get("full_name", ""),
            profile_image=user.get("profile_image"),
        )
        insert_res = await db.profiles.insert_one(existing)
        existing["_id"] = insert_res.inserted_id

    updates = payload.model_dump(exclude_unset=True)
    now = datetime.now(timezone.utc)
    updates["updated_at"] = now

    merged = {**existing, **updates}

    if mark_completed:
        _validate_onboarding_completeness(merged, user)
        updates["onboarding_completed"] = True
        updates["current_step"] = 7

    await db.profiles.update_one(
        {"user_id": user_oid},
        {"$set": updates},
    )

    # Keep user identity fields in sync when updated during onboarding/profile edit
    user_sync: Dict[str, Any] = {}
    if "full_name" in updates and updates["full_name"]:
        user_sync["full_name"] = updates["full_name"].strip()
    if "profile_image" in updates:
        user_sync["profile_image"] = updates["profile_image"]
    if user_sync:
        user_sync["updated_at"] = now
        await db.users.update_one({"_id": user_oid}, {"$set": user_sync})

    updated_doc = await db.profiles.find_one({"user_id": user_oid})
    return serialize_profile(updated_doc, user=user)


async def get_onboarding_status(user: Dict[str, Any]) -> Dict[str, Any]:
    """Return onboarding completion state and last saved step for the authenticated user."""
    profile = await get_or_create_profile(user)
    return {
        "user_id": profile["user_id"],
        "onboarding_completed": profile["onboarding_completed"],
        "current_step": profile["current_step"],
    }


def _validate_onboarding_completeness(profile_data: Dict[str, Any], user: Dict[str, Any]) -> None:
    """Ensure required onboarding steps are populated before marking onboarding complete."""
    errors = []

    full_name = (profile_data.get("full_name") or user.get("full_name") or "").strip()
    if len(full_name) < 2:
        errors.append("Full name is required.")
    if not (profile_data.get("biography") or "").strip():
        errors.append("Short biography is required.")
    if not (profile_data.get("country") or "").strip():
        errors.append("Country is required.")
    if not profile_data.get("interests"):
        errors.append("Select at least one learning interest.")
    if not profile_data.get("learning_goals"):
        errors.append("Add at least one skill you want to learn.")
    if not profile_data.get("languages"):
        errors.append("Select at least one language.")

    availability = profile_data.get("availability") or {}
    if not availability.get("days"):
        errors.append("Select at least one available day.")
    if not (availability.get("timezone") or "").strip():
        errors.append("Timezone is required.")

    preferences = profile_data.get("learning_preferences") or {}
    if not preferences.get("formats"):
        errors.append("Select at least one learning preference.")

    if errors:
        raise AppException(
            message=errors[0],
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="ONBOARDING_INCOMPLETE",
            details=errors,
        )
