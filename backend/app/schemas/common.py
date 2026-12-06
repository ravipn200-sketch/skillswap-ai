from typing import Generic, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard API response envelope."""

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None


class HealthResponse(BaseModel):
    """Health check payload."""

    status: str
    app_name: str
    version: str
    environment: str
    database: str
    database_name: str
