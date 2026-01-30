"""Data access layer - repositories for each domain."""

from datetime import datetime
from typing import Dict, List, Optional
from .connection import get_db_connection


class TicketRepository:
    """Repository for Jira ticket data access."""
    
    @staticmethod
    def log_ticket(issue_key: str, hour: int, date: str, status: str = "open"):
        """Log a Jira ticket."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO jira_tickets (issue_key, hour, date, status, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (issue_key, hour, date, status, datetime.now()))
            conn.commit()
    
    @staticmethod
    def get_tickets(start_date: str, end_date: str) -> List[Dict]:
        """Get all tickets in date range."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM jira_tickets
                WHERE date BETWEEN ? AND ?
                ORDER BY date, hour
            """, (start_date, end_date))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_ticket_count_by_hour(start_date: str, end_date: str, status: str = "open") -> List[Dict]:
        """Get ticket counts by hour."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT date, hour, COUNT(*) as ticket_count
                FROM jira_tickets
                WHERE date BETWEEN ? AND ? AND status = ?
                GROUP BY date, hour
                ORDER BY date, hour
            """, (start_date, end_date, status))
            return [dict(row) for row in cursor.fetchall()]


class StaffRepository:
    """Repository for staff availability data access."""
    
    @staticmethod
    def log_availability(available_count: int, hour: int, date: str):
        """Log staff availability."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO staff_availability (hour, date, available_staff, timestamp)
                VALUES (?, ?, ?, ?)
            """, (hour, date, available_count, datetime.now()))
            conn.commit()
    
    @staticmethod
    def get_availability(start_date: str, end_date: str) -> List[Dict]:
        """Get all availability records in date range."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM staff_availability
                WHERE date BETWEEN ? AND ?
                ORDER BY date, hour
            """, (start_date, end_date))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_availability_by_hour(start_date: str, end_date: str) -> List[Dict]:
        """Get availability grouped by hour."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT date, hour, available_staff
                FROM staff_availability
                WHERE date BETWEEN ? AND ?
                ORDER BY date, hour
            """, (start_date, end_date))
            return [dict(row) for row in cursor.fetchall()]


class CredentialRepository:
    """Repository for credential data access."""
    
    @staticmethod
    def save(service: str, api_key: str):
        """Save credential for a service."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO credentials (service, api_key)
                VALUES (?, ?)
            """, (service, api_key))
            conn.commit()
    
    @staticmethod
    def get_by_service(service: str) -> Optional[str]:
        """Get credential for a service."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT api_key FROM credentials WHERE service = ?
            """, (service,))
            row = cursor.fetchone()
            return row[0] if row else None
    
    @staticmethod
    def delete(service: str):
        """Delete credential for a service."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM credentials WHERE service = ?
            """, (service,))
            conn.commit()
    
    @staticmethod
    def list_all() -> List[str]:
        """List all service names with credentials."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT service FROM credentials ORDER BY service
            """)
            return [row[0] for row in cursor.fetchall()]
