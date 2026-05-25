"""Pydantic models for API"""

from pydantic import BaseModel


class Status(BaseModel):
    """Status response model"""

    status: str
    version: str
    message: str


class HAEntity(BaseModel):
    """Home Assistant entity model"""

    entity_id: str
    state: str
    attributes: dict = {}


class HAMessage(BaseModel):
    """Home Assistant message model"""

    type: str
    payload: dict | None = None


class ServiceCall(BaseModel):
    """Service call model"""

    domain: str
    service: str
    service_data: dict | None = None
