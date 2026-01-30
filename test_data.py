"""
Test/Demo script to populate sample data into EasyView.

Run this to test the dashboard with sample data:
    python test_data.py
"""

import sqlite3
from datetime import datetime, timedelta
from core.database import init_db, get_db_connection
import random


def populate_sample_data():
    """Populate database with sample hourly data for testing."""
    
    print("🔧 Initializing database...")
    init_db()
    
    print("📊 Populating sample data...")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Generate data for the last 7 days
        today = datetime.now().date()
        
        for day_offset in range(7):
            current_date = today - timedelta(days=day_offset)
            date_str = current_date.strftime("%Y-%m-%d")
            
            # For each hour of the day
            for hour in range(24):
                # Random staff availability (3-8 people)
                available_staff = random.randint(3, 8)
                
                cursor.execute("""
                    INSERT OR REPLACE INTO staff_availability 
                    (hour, date, available_staff, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (hour, date_str, available_staff, datetime.now()))
                
                # Random ticket count (0-10 tickets per hour)
                ticket_count = random.randint(0, 10)
                
                for i in range(ticket_count):
                    issue_key = f"SAMPLE-{date_str.replace('-', '')}{hour:02d}{i:02d}"
                    cursor.execute("""
                        INSERT OR IGNORE INTO jira_tickets 
                        (issue_key, hour, date, status, timestamp)
                        VALUES (?, ?, ?, ?, ?)
                    """, (issue_key, hour, date_str, "open", datetime.now()))
        
        conn.commit()
        print(f"✅ Populated data for last 7 days")
        print(f"   - Staff availability: 24 hours × 7 days")
        print(f"   - Jira tickets: ~5 tickets/hour average")


def verify_data():
    """Verify the sample data was created."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Count records
        cursor.execute("SELECT COUNT(*) FROM staff_availability")
        staff_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM jira_tickets")
        ticket_count = cursor.fetchone()[0]
        
        print(f"\n📈 Data Verification:")
        print(f"   - Staff availability records: {staff_count}")
        print(f"   - Jira ticket records: {ticket_count}")
        
        if staff_count > 0 and ticket_count > 0:
            print("\n✅ Sample data created successfully!")
            print("\nYou can now:")
            print("  1. Start the FastAPI backend: python -m uvicorn backend.main:app --reload")
            print("  2. Start Streamlit: streamlit run dashboard.py")
            print("  3. Select 'Last 7 Days' to see the sample data")
        else:
            print("\n❌ Something went wrong with data creation")


if __name__ == "__main__":
    try:
        populate_sample_data()
        verify_data()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
