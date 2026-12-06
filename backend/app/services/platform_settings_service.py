from datetime import datetime, timezone
from typing import Any, Dict

from app.core.config import get_settings
from app.services.database_service import DatabaseService


async def get_ai_platform_settings() -> Dict[str, Any]:
    """Load persisted AI platform settings from MongoDB, falling back to env defaults."""
    settings = get_settings()
    db = DatabaseService.get_db()
    doc = await db.platform_settings.find_one({"setting_key": "ai_config"}) if db is not None else None

    return {
        "setting_key": "ai_config",
        "ai_daily_message_limit": int(
            (doc or {}).get("ai_daily_message_limit", settings.AI_DAILY_MESSAGE_LIMIT)
        ),
        "provider": (doc or {}).get("provider", settings.AI_PROVIDER),
        "model": (doc or {}).get("model", settings.AI_MODEL),
        "is_configured": bool(settings.AI_API_KEY),
        "updated_by": (doc or {}).get("updated_by"),
        "updated_at": (
            doc["updated_at"].isoformat()
            if doc and hasattr(doc.get("updated_at"), "isoformat")
            else (doc or {}).get("updated_at")
        ),
    }


async def update_ai_platform_settings(
    daily_message_limit: int,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    """Persist AI daily usage limit in MongoDB platform_settings."""
    db = DatabaseService.get_db()
    settings = get_settings()
    now = datetime.now(timezone.utc)

    await db.platform_settings.update_one(
        {"setting_key": "ai_config"},
        {
            "$set": {
                "setting_key": "ai_config",
                "ai_daily_message_limit": int(daily_message_limit),
                "provider": settings.AI_PROVIDER,
                "model": settings.AI_MODEL,
                "updated_by": actor.get("id"),
                "updated_at": now,
            }
        },
        upsert=True,
    )
    return await get_ai_platform_settings()
