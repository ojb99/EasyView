"""Database connection and management."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).parent.parent / "data" / "easyview.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


class DatabaseConnection:
    """Database connection singleton."""
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._ensure_initialized()
    
    def _ensure_initialized(self):
        """Ensure database is initialized."""
        conn = sqlite3.connect(self.db_path)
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
        
        # Credentials table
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
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()


# Global instance
_db_instance = None


def get_db_connection():
    """Get database connection context manager."""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConnection()
    return _db_instance.get_connection()
