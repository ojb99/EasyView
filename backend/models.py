"""Pydantic request/response models for API validation."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class JiraWebhookPayload(BaseModel):
    """Jira webhook payload model."""
    issue: dict
    changelog: Optional[dict] = None


class JiraCredentialInput(BaseModel):
    """Jira credential input model."""
    api_key: str = Field(..., min_length=1)
    domain: str = Field(..., min_length=1)


class GraphCredentialInput(BaseModel):
    """Microsoft Graph credential input model."""
    access_token: str = Field(..., min_length=1)


class StaffAvailabilityInput(BaseModel):
    """Staff availability input model."""
    available_count: int = Field(..., ge=0)


class ValidationResponse(BaseModel):
    """Validation response model."""
    status: str
    service: str
    message: Optional[str] = None


class HourlyAggregateResponse(BaseModel):
    """Hourly aggregate response model."""
    timestamp: str
    hour: int
    date: str
    available_staff: int
    new_jira_tickets: int
    load_factor: float


class HealthCheckResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str


class WebhookLogResponse(BaseModel):
    """Webhook logging response model."""
    status: str
    issue_key: Optional[str] = None
    hour: int
    date: str


class StaffAvailabilityLogResponse(BaseModel):
    """Staff availability logging response model."""
    status: str
    available_staff: int
    hour: int
    date: str
