from fastapi import APIRouter
from app.routes.achievement_routes import router as achievement_router
from app.routes.admin_routes import router as admin_router
from app.routes.ai_routes import router as ai_router
from app.routes.auth import router as auth_router
from app.routes.certificate_routes import router as certificate_router
from app.routes.community_routes import router as community_router
from app.routes.courses import router as courses_router
from app.routes.dashboard import router as dashboard_router
from app.routes.health import router as health_router
from app.routes.matching_routes import router as matching_router
from app.routes.mentorship_routes import router as mentorship_router
from app.routes.messaging_routes import router as messaging_router
from app.routes.profile import router as profile_router
from app.routes.progress_routes import router as progress_router
from app.routes.skills import router as skills_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(profile_router)
api_v1_router.include_router(dashboard_router)
api_v1_router.include_router(skills_router)
api_v1_router.include_router(courses_router)
api_v1_router.include_router(matching_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(community_router)
api_v1_router.include_router(mentorship_router)
api_v1_router.include_router(messaging_router)
api_v1_router.include_router(progress_router)
api_v1_router.include_router(achievement_router)
api_v1_router.include_router(certificate_router)
api_v1_router.include_router(admin_router)
