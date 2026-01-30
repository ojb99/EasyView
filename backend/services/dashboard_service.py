"""Dashboard service - aggregation and load factor logic."""

from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd
from backend.database import StaffRepository, TicketRepository


class DashboardService:
    """Service for dashboard aggregation and analysis."""
    
    @staticmethod
    def get_hourly_aggregates(start_date: str, end_date: str) -> List[Dict]:
        """
        Get hourly aggregated data with staff count and ticket count.
        
        Ensures every hour in the range is represented, even with zero counts.
        Calculates load factor (tickets/staff or just tickets if staff=0).
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            List of dicts with hourly aggregates
        """
        # Query staff availability
        staff_data = StaffRepository.get_availability_by_hour(start_date, end_date)
        staff_df = pd.DataFrame(staff_data) if staff_data else pd.DataFrame()
        
        # Query Jira tickets
        ticket_data = TicketRepository.get_ticket_count_by_hour(start_date, end_date)
        jira_df = pd.DataFrame(ticket_data) if ticket_data else pd.DataFrame()
        
        # Create complete hour range
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        hour_range = pd.date_range(start=start, end=end, freq='H')
        
        # Create base dataframe with all hours
        complete_df = pd.DataFrame({
            'timestamp': hour_range,
            'date': hour_range.strftime('%Y-%m-%d'),
            'hour': hour_range.hour
        })
        
        # Merge staff data
        if not staff_df.empty:
            staff_df['date'] = staff_df['date'].astype(str)
            complete_df = complete_df.merge(
                staff_df[['date', 'hour', 'available_staff']],
                on=['date', 'hour'],
                how='left'
            )
        else:
            complete_df['available_staff'] = 0
        
        # Merge jira data
        if not jira_df.empty:
            jira_df['date'] = jira_df['date'].astype(str)
            complete_df = complete_df.merge(
                jira_df[['date', 'hour', 'ticket_count']],
                on=['date', 'hour'],
                how='left'
            )
        else:
            complete_df['ticket_count'] = 0
        
        # Fill NaN with 0
        complete_df = complete_df.fillna(0)
        complete_df['available_staff'] = complete_df['available_staff'].astype(int)
        complete_df['new_jira_tickets'] = complete_df['ticket_count'].astype(int)
        
        # Calculate load factor (bottleneck indicator)
        # load_factor = tickets / staff (null-safe)
        complete_df['load_factor'] = complete_df.apply(
            lambda row: (row['new_jira_tickets'] / row['available_staff'] 
                         if row['available_staff'] > 0 else row['new_jira_tickets']),
            axis=1
        )
        
        # Format timestamp
        complete_df['timestamp'] = complete_df['timestamp'].astype(str)
        
        # Select required columns
        result_df = complete_df[['timestamp', 'hour', 'date', 'available_staff', 'new_jira_tickets', 'load_factor']]
        
        # Convert to list of dicts
        return result_df.to_dict('records')
    
    @staticmethod
    def get_hourly_aggregates_today() -> List[Dict]:
        """
        Get hourly aggregated data for today.
        
        Returns:
            List of hourly aggregates for the current date
        """
        today = datetime.now().strftime("%Y-%m-%d")
        return DashboardService.get_hourly_aggregates(today, today)
