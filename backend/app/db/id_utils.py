import uuid
from typing import Any


def new_uuid() -> uuid.UUID:
    return uuid.uuid4()


def is_valid_uuid(raw: Any) -> bool:
    if isinstance(raw, uuid.UUID):
        return True
    if not isinstance(raw, str) or not raw.strip():
        return False
    try:
        uuid.UUID(raw.strip())
        return True
    except ValueError:
        return False


def parse_uuid(raw: Any) -> uuid.UUID:
    if isinstance(raw, uuid.UUID):
        return raw
    return uuid.UUID(str(raw).strip())
