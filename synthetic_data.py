"""
synthetic_data.py

Generates fully synthetic patient records for demonstration purposes only.
No real patient data is used anywhere in this app.
"""

import random
from datetime import date, timedelta

from crud import create_patient, patient_count

# Fixed option lists used both for generating fake data and for populating
# dropdowns in the Streamlit forms, so the demo data stays consistent with
# what a physician can pick when adding a new patient.
FIRST_NAMES = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer",
               "Michael", "Linda", "William", "Elizabeth", "David", "Barbara",
               "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah"]

LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
              "Miller", "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson",
              "Taylor", "Thomas", "Moore", "Jackson"]

GENDERS = ["Female", "Male", "Other"]

DIAGNOSES = ["Hypertension", "Type 2 Diabetes", "Asthma", "Migraine",
             "Seasonal Allergies", "Common Cold", "Lower Back Pain",
             "Anxiety Disorder", "Influenza", "Osteoarthritis"]

PHYSICIANS = ["Dr. Patel", "Dr. Nguyen", "Dr. Okafor", "Dr. Rossi",
              "Dr. Kim", "Dr. Andersen"]


def _random_visit_date() -> str:
    """Return a random date (as ISO string) within the last 2 years."""
    days_ago = random.randint(0, 365 * 2)
    return (date.today() - timedelta(days=days_ago)).isoformat()


def generate_synthetic_patients(n: int = 40) -> list[dict]:
    """Build a list of n synthetic patient records (as dicts)."""
    records = []
    for i in range(1, n + 1):
        records.append({
            "patient_id": f"P{i:04d}",
            "full_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "age": random.randint(1, 95),
            "gender": random.choice(GENDERS),
            "diagnosis": random.choice(DIAGNOSES),
            "physician": random.choice(PHYSICIANS),
            "visit_date": _random_visit_date(),
        })
    return records


def seed_if_empty(n: int = 40) -> None:
    """Populate the database with synthetic patients, but only if it's
    currently empty. Prevents re-seeding every time the app restarts."""
    if patient_count() == 0:
        for record in generate_synthetic_patients(n):
            create_patient(**record)
