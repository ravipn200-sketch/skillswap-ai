from fastapi import APIRouter, Response, status
from app.core.config import get_settings
from app.schemas.common import APIResponse, HealthResponse
from app.services.database_service import DatabaseService
from app.utils.responses import success_response

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=APIResponse[HealthResponse])
async def health_check():
    """Verify API availability, PostgreSQL connectivity, and AI provider readiness."""
    settings = get_settings()
    db_connected = await DatabaseService.check_connection()
    payload = HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database="connected" if db_connected else "disconnected",
        database_name="postgresql",
    )
    data = payload.model_dump()
    data["ai_configured"] = settings.is_ai_configured
    return success_response(data=data, message="Service is running")


@router.get("/health/live", response_model=APIResponse)
async def liveness_probe():
    """Lightweight liveness probe confirming the ASGI process is responsive."""
    settings = get_settings()
    return success_response(
        data={"status": "alive", "version": settings.APP_VERSION},
        message="Process is alive",
    )


@router.get("/health/ready", response_model=APIResponse)
async def readiness_probe(response: Response):
    """Readiness probe requiring verified PostgreSQL connectivity."""
    settings = get_settings()
    db_connected = await DatabaseService.check_connection()
    if not db_connected:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return APIResponse(
            success=False,
            message="Database is not reachable.",
            data={
                "status": "not_ready",
                "database": "disconnected",
                "ai_configured": settings.is_ai_configured,
                "version": settings.APP_VERSION,
            },
        )
    return success_response(
        data={
            "status": "ready",
            "database": "connected",
            "database_backend": "postgresql",
            "ai_configured": settings.is_ai_configured,
            "version": settings.APP_VERSION,
        },
        message="Service is ready",
    )
