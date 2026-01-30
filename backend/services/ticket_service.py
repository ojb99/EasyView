"""Ticket service - Jira ticket operations."""

from datetime import datetime
from typing import Dict, Optional
from backend.database import TicketRepository
from backend.models import JiraWebhookPayload


class TicketService:
    """Service for Jira ticket operations."""
    
    @staticmethod
    def log_from_webhook(payload: JiraWebhookPayload) -> Dict:
        """
        Log ticket from Jira webhook payload.
        
        Args:
            payload: Jira webhook payload
            
        Returns:
            Logging result dict
        """
        try:
            issue_key = payload.issue.get("key")
            status = payload.issue.get("fields", {}).get("status", {}).get("name", "open")
            
            # Extract timestamp and hour
            now = datetime.now()
            hour = now.hour
            date = now.strftime("%Y-%m-%d")
            
            # Log to database
            TicketRepository.log_ticket(issue_key, hour, date, status)
            
            return {
                "status": "logged",
                "issue_key": issue_key,
                "hour": hour,
                "date": date
            }
        except Exception as e:
            raise ValueError(f"Failed to log ticket: {str(e)}")
    
    @staticmethod
    def get_tickets_by_date_range(start_date: str, end_date: str) -> list:
        """Get all tickets in date range."""
        return TicketRepository.get_tickets(start_date, end_date)
    
    @staticmethod
    def get_ticket_count_by_hour(start_date: str, end_date: str) -> list:
        """Get ticket counts grouped by hour."""
        return TicketRepository.get_ticket_count_by_hour(start_date, end_date)
