"""Staff service - staff availability operations."""

from datetime import datetime
from typing import Dict
from backend.database import StaffRepository


class StaffService:
    """Service for staff availability operations."""
    
    @staticmethod
    def log_availability(available_count: int) -> Dict:
        """
        Log staff availability for current hour.
        
        Args:
            available_count: Number of available staff
            
        Returns:
            Logging result dict
        """
        try:
            now = datetime.now()
            hour = now.hour
            date = now.strftime("%Y-%m-%d")
            
            StaffRepository.log_availability(available_count, hour, date)
            
            return {
                "status": "logged",
                "available_staff": available_count,
                "hour": hour,
                "date": date
            }
        except Exception as e:
            raise ValueError(f"Failed to log availability: {str(e)}")
    
    @staticmethod
    def get_availability_by_date_range(start_date: str, end_date: str) -> list:
        """Get all availability records in date range."""
        return StaffRepository.get_availability(start_date, end_date)
    
    @staticmethod
    def get_availability_by_hour(start_date: str, end_date: str) -> list:
        """Get availability grouped by hour."""
        return StaffRepository.get_availability_by_hour(start_date, end_date)
