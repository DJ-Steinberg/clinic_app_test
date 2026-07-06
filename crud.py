"""
crud.py

All Create / Read / Update / Delete operations on the patients table.
Keeping these functions separate from the Streamlit UI means the UI code
never has to write raw SQL.
"""

import pandas as pd

from database import get_connection


def create_patient(patient_id: str, full_name: str, age: int, gender: str,
                    diagnosis: str, physician: str, visit_date: str) -> None:
    """Insert a new patient record. Raises sqlite3.IntegrityError if the
    patient_id already exists (it's the primary key)."""
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO patients (patient_id, full_name, age, gender, diagnosis, physician, visit_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (patient_id, full_name, age, gender, diagnosis, physician, visit_date),
        )
        conn.commit()
    finally:
        # Must close even on failure (e.g. duplicate ID), otherwise the
        # connection lingers and locks the database for later calls.
        conn.close()


def read_all_patients() -> pd.DataFrame:
    """Return every patient record as a DataFrame (used by both the
    records table and the dashboard)."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM patients ORDER BY patient_id", conn)
    conn.close()
    return df


def read_patient(patient_id: str) -> dict | None:
    """Return a single patient record as a dict, or None if not found."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM patients WHERE patient_id = ?", (patient_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_patient(patient_id: str, full_name: str, age: int, gender: str,
                    diagnosis: str, physician: str, visit_date: str) -> None:
    """Overwrite all editable fields for an existing patient."""
    conn = get_connection()
    try:
        conn.execute(
            """
            UPDATE patients
            SET full_name = ?, age = ?, gender = ?, diagnosis = ?, physician = ?, visit_date = ?
            WHERE patient_id = ?
            """,
            (full_name, age, gender, diagnosis, physician, visit_date, patient_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_patient(patient_id: str) -> None:
    """Remove a patient record by ID."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
        conn.commit()
    finally:
        conn.close()


def patient_count() -> int:
    """Quick row count, used to decide whether to seed synthetic data."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    conn.close()
    return count
