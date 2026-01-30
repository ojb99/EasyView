"""Ticket and staff availability routes."""

from fastapi import APIRouter, HTTPException, Depends
from backend.models import JiraWebhookPayload, StaffAvailabilityInput, WebhookLogResponse, StaffAvailabilityLogResponse
from backend.services import TicketService, StaffService

router = APIRouter(tags=["tickets"])


def get_ticket_service():
    """Dependency injection for TicketService."""
    return TicketService()


def get_staff_service():
    """Dependency injection for StaffService."""
    return StaffService()


@router.post("/webhook/jira", response_model=WebhookLogResponse)
async def jira_webhook(
    payload: JiraWebhookPayload,
    service: TicketService = Depends(get_ticket_service)
):
    """
    Handle incoming Jira webhooks.
    
    Logs ticket events to SQLite with timestamp and hour extraction.
    """
    try:
        result = service.log_from_webhook(payload)
        return WebhookLogResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/ingest/staff-availability", response_model=StaffAvailabilityLogResponse)
async def ingest_staff_availability(
    input: StaffAvailabilityInput,
    service: StaffService = Depends(get_staff_service)
):
    """
    Ingest staff availability count for the current hour.
    
    Args:
        input: Number of available staff members
        
    Returns:
        Confirmation of logged data
    """
    try:
        result = service.log_availability(input.available_count)
        return StaffAvailabilityLogResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
