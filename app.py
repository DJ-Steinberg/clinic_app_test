"""
app.py

Main Streamlit entry point for the clinic patient management app.
Run with:  streamlit run app.py

This module wires the other modules together (database, crud, synthetic_data,
dashboard) and defines the UI: patient record management (CRUD) and the
physician dashboard. It contains no direct SQL.
"""

import sqlite3
from datetime import date

import streamlit as st

from database import init_db
from crud import (
    create_patient,
    read_all_patients,
    read_patient,
    update_patient,
    delete_patient,
)
from synthetic_data import seed_if_empty, GENDERS, DIAGNOSES, PHYSICIANS
from dashboard import render_dashboard

st.set_page_config(page_title="Clinic Patient Manager", page_icon="🩺", layout="wide")

# Create the table (if needed) and seed synthetic demo data (if the table
# is empty). Both are safe to run on every app start.
init_db()
seed_if_empty()


def patient_form(defaults: dict | None = None, key_prefix: str = "add"):
    """Render the shared patient input form.

    `defaults` pre-fills the fields (used for editing an existing patient).
    Returns the submitted values as a dict, or None if not yet submitted.
    """
    defaults = defaults or {}

    with st.form(key=f"{key_prefix}_form", clear_on_submit=(key_prefix == "add")):
        patient_id = st.text_input(
            "Patient ID", value=defaults.get("patient_id", ""),
            disabled=(key_prefix == "edit"),  # ID can't be changed once created
        )
        full_name = st.text_input("Full Name", value=defaults.get("full_name", ""))

        col1, col2 = st.columns(2)
        age = col1.number_input(
            "Age", min_value=0, max_value=120,
            value=defaults.get("age", 30),
        )
        gender = col2.selectbox(
            "Gender", GENDERS,
            index=GENDERS.index(defaults["gender"]) if "gender" in defaults else 0,
        )

        diagnosis = st.selectbox(
            "Primary Diagnosis", DIAGNOSES,
            index=DIAGNOSES.index(defaults["diagnosis"]) if "diagnosis" in defaults else 0,
        )
        physician = st.selectbox(
            "Attending Physician", PHYSICIANS,
            index=PHYSICIANS.index(defaults["physician"]) if "physician" in defaults else 0,
        )
        visit_date = st.date_input(
            "Visit Date",
            value=date.fromisoformat(defaults["visit_date"]) if "visit_date" in defaults else date.today(),
        )

        submitted = st.form_submit_button("Save")

    if submitted:
        return {
            "patient_id": patient_id.strip(),
            "full_name": full_name.strip(),
            "age": int(age),
            "gender": gender,
            "diagnosis": diagnosis,
            "physician": physician,
            "visit_date": visit_date.isoformat(),
        }
    return None


def page_dashboard():
    st.title("🩺 Physician Dashboard")

    df = read_all_patients()

    # --- Filters --------------------------------------------------------
    st.subheader("Filters")
    col1, col2, col3 = st.columns(3)

    diagnosis_filter = col1.multiselect("Diagnosis", sorted(df["diagnosis"].unique()))
    physician_filter = col2.multiselect("Physician", sorted(df["physician"].unique()))

    if not df.empty:
        min_date = date.fromisoformat(df["visit_date"].min())
        max_date = date.fromisoformat(df["visit_date"].max())
        date_range = col3.date_input("Visit Date Range", value=(min_date, max_date))
    else:
        date_range = None

    filtered_df = df.copy()
    if diagnosis_filter:
        filtered_df = filtered_df[filtered_df["diagnosis"].isin(diagnosis_filter)]
    if physician_filter:
        filtered_df = filtered_df[filtered_df["physician"].isin(physician_filter)]
    if date_range and len(date_range) == 2:
        start, end = date_range
        filtered_df = filtered_df[
            (filtered_df["visit_date"] >= start.isoformat())
            & (filtered_df["visit_date"] <= end.isoformat())
        ]

    st.divider()
    render_dashboard(filtered_df)


def handle_add_patient(result: dict) -> None:
    """Validate a submitted patient form and insert it into the database.

    Shared by the dedicated "New Patient" page and the Add Patient tab so
    the validation and error handling live in one place.
    """
    if not result["patient_id"] or not result["full_name"]:
        st.error("Patient ID and Full Name are required.")
    else:
        try:
            create_patient(**result)
            st.success(f"Patient {result['patient_id']} added to the database.")
        except sqlite3.IntegrityError:
            st.error(f"Patient ID '{result['patient_id']}' already exists.")


def page_new_patient():
    st.title("🆕 New Patient Sign-Up")
    st.write("Register a new patient and add them to the database.")
    result = patient_form(key_prefix="add")
    if result:
        handle_add_patient(result)


def page_manage_patients():
    st.title("📋 Patient Records")

    tab_view, tab_add, tab_edit_delete = st.tabs(["View All", "Add Patient", "Edit / Delete Patient"])

    with tab_view:
        df = read_all_patients()
        st.dataframe(df, width="stretch", hide_index=True)

    with tab_add:
        st.subheader("Add a New Patient")
        result = patient_form(key_prefix="add")
        if result:
            handle_add_patient(result)

    with tab_edit_delete:
        st.subheader("Edit or Delete a Patient")
        df = read_all_patients()
        ids = df["patient_id"].tolist()

        if not ids:
            st.info("No patients in the database yet.")
        else:
            selected_id = st.selectbox("Select Patient ID", ids)
            patient = read_patient(selected_id)

            result = patient_form(defaults=patient, key_prefix="edit")
            if result:
                update_patient(
                    patient_id=selected_id,
                    full_name=result["full_name"],
                    age=result["age"],
                    gender=result["gender"],
                    diagnosis=result["diagnosis"],
                    physician=result["physician"],
                    visit_date=result["visit_date"],
                )
                st.success(f"Patient {selected_id} updated.")

            st.divider()
            if st.button("Delete This Patient", type="primary"):
                delete_patient(selected_id)
                st.success(f"Patient {selected_id} deleted.")
                st.rerun()


# --- Sidebar navigation --------------------------------------------------
st.sidebar.title("Clinic Patient Manager")
page = st.sidebar.radio("Go to", ["Dashboard", "New Patient", "Patient Records"])

if page == "Dashboard":
    page_dashboard()
elif page == "New Patient":
    page_new_patient()
else:
    page_manage_patients()
