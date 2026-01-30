"""Hourly aggregation logic for staff availability and Jira tickets."""

import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd
from core.database import get_db_connection


def get_hourly_data(start_date: str, end_date: str) -> List[Dict]:
    """
    Query SQLite and return hourly aggregated data with staff count and ticket count.
    
    Ensures every hour in the range is represented, even with zero counts.
    Uses a CTE and Pandas to fill gaps.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        
    Returns:
        List of dicts with keys: timestamp, hour, date, available_staff, new_jira_tickets, load_factor
    """
    with get_db_connection() as conn:
        # Query staff availability
        staff_query = """
            SELECT date, hour, available_staff
            FROM staff_availability
            WHERE date BETWEEN ? AND ?
            ORDER BY date, hour
        """
        staff_df = pd.read_sql_query(
            staff_query,
            conn,
            params=(start_date, end_date)
        )
        
        # Query Jira tickets
        jira_query = """
            SELECT date, hour, COUNT(*) as ticket_count
            FROM jira_tickets
            WHERE date BETWEEN ? AND ? AND status = 'open'
            GROUP BY date, hour
        """
        jira_df = pd.read_sql_query(
            jira_query,
            conn,
            params=(start_date, end_date)
        )
    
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
    
    # Return relevant columns
    return complete_df[['timestamp', 'hour', 'date', 'available_staff', 
                         'new_jira_tickets', 'load_factor']].to_dict('records')


def get_hourly_data_for_date(target_date: str) -> List[Dict]:
    """
    Get hourly data for a single date (common use case for dashboard).
    
    Args:
        target_date: Date in YYYY-MM-DD format
        
    Returns:
        List of dicts with hourly aggregations
    """
    return get_hourly_data(target_date, target_date)
