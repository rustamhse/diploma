# Здесь будут Pydantic-схемы для Requirements JSON

from pydantic import BaseModel, Field
from typing import List, Optional

# --- ENDPOINT SCHEMAS ---


class RequestParam(BaseModel):
    """Single request parameter schema"""

    name: str
    type: str
    required: bool = True


class EndpointRequest(BaseModel):
    """Overall endpoint parameters list schema"""

    query_params: List[RequestParam] = []
    body_params: List[RequestParam] = []


class EndpointResponse(BaseModel):
    """Endpoint response schema"""

    success_type: str


class EndpointSpec(BaseModel):
    """Single endpoint schema"""

    path: str
    method: str
    business_intent: str
    request: EndpointRequest
    response: EndpointResponse


# --- DATABASE MODELS SCHEMAS ---


class ModelField(BaseModel):
    """Database model field schema"""

    name: str
    type: str
    required: bool


class ModelSpec(BaseModel):
    """Database model schema"""

    entity_name: str
    description: str
    fields: List[ModelField] = []


# --- REQUIREMENTS SCHEMA ---


class RequirementsDocument(BaseModel):
    """Requirements document schema"""

    feature_id: str
    name: str
    models: List[ModelSpec] = []
    endpoints: List[EndpointSpec] = []
