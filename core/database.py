"""SQLite database setup and connection management."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "data" / "easyview.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_db():
    """Initialize database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Staff availability table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME NOT NULL,
            hour INTEGER NOT NULL,
            date TEXT NOT NULL,
            available_staff INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Jira tickets table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jira_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_key TEXT UNIQUE NOT NULL,
            timestamp DATETIME NOT NULL,
            hour INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Credentials table (encrypted in production)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT UNIQUE NOT NULL,
            api_key TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def log_staff_availability(available_count: int, hour: int, date: str):
    """Log staff availability for a given hour."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO staff_availability (hour, date, available_staff, timestamp)
            VALUES (?, ?, ?, ?)
        """, (hour, date, available_count, datetime.now()))
        conn.commit()


def log_jira_ticket(issue_key: str, hour: int, date: str, status: str = "open"):
    """Log a Jira ticket arrival."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO jira_tickets (issue_key, hour, date, status, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (issue_key, hour, date, status, datetime.now()))
        conn.commit()


def save_credentials(service: str, api_key: str):
    """Save credentials securely (should be encrypted in production)."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO credentials (service, api_key)
            VALUES (?, ?)
        """, (service, api_key))
        conn.commit()


def get_credentials(service: str) -> str | None:
    """Retrieve credentials."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM credentials WHERE service = ?", (service,))
        row = cursor.fetchone()
        return row[0] if row else None
