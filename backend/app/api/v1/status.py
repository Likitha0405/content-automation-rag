from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.system import StatusResponse

router = APIRouter(tags=["Status"])


@router.get("/status", response_model=StatusResponse)
def api_status():
    settings = get_settings()
    return StatusResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        api_status="operational",
        modules={
            "database": "configured",
            "authentication": "not implemented",
            "rag": "not implemented",
        },
    )