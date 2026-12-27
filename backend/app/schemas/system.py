from pydantic import BaseModel


class RootResponse(BaseModel):
    message: str
    version: str
    docs_url: str


class HealthResponse(BaseModel):
    status: str


class StatusResponse(BaseModel):
    app_name: str
    version: str
    environment: str
    api_status: str
    modules: dict[str, str]

class DatabaseHealthResponse(BaseModel):
    status: str
    pgvector_version: str