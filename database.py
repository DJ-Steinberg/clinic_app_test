"""
database.py

Handles the SQLite connection and schema for the clinic app.
This is the only module that knows about table/column names at the SQL level.
"""

import sqlite3
from pathlib import Path

# Database file lives next to this script, so the app works regardless of
# the folder it's launched from.
DB_PATH = Path(__file__).parent / "clinic.db"


def get_connection() -> sqlite3.Connection:
    """Open a new connection to the clinic database.

    Row factory is set to sqlite3.Row so query results can be accessed
    both by column name (row["age"]) and by index (row[2]).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the patients table if it doesn't already exist.

    Safe to call every time the app starts (CREATE TABLE IF NOT EXISTS).
    """
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            patient_id  TEXT PRIMARY KEY,
            full_name   TEXT NOT NULL,
            age         INTEGER NOT NULL,
            gender      TEXT NOT NULL,
            diagnosis   TEXT NOT NULL,
            physician   TEXT NOT NULL,
            visit_date  TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()
