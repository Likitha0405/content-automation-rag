from fastapi import APIRouter

from app.api import system
from app.schemas.system import DatabaseHealthResponse, HealthResponse

router = APIRouter(tags=["Health"])

router.add_api_route("/health", system.health_check, response_model=HealthResponse)
router.add_api_route(
    "/health/database", system.database_health, response_model=DatabaseHealthResponse
)