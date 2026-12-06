from typing import Any, Dict


def success_response(data: Any = None, message: str = "OK") -> Dict[str, Any]:
    """Build a standard success response dictionary."""
    return {
        "success": True,
        "message": message,
        "data": data,
    }
