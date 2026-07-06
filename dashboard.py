"""
dashboard.py

Renders the physician dashboard: summary metrics and distribution charts
for a (possibly filtered) set of patient records.
"""

import pandas as pd
import plotly.express as px
import streamlit as st


def render_dashboard(df: pd.DataFrame) -> None:
    """Draw the dashboard for the given patient DataFrame.

    The caller is responsible for filtering; this function only displays.
    """
    if df.empty:
        st.info("No patients match the selected filters.")
        return

    # --- Summary metrics ---------------------------------------------
    col1, col2 = st.columns(2)
    col1.metric("Total Patients", len(df))
    col2.metric("Average Age", f"{df['age'].mean():.1f} yrs")

    st.divider()

    # --- Distribution charts ------------------------------------------
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Diagnosis Distribution")
        diagnosis_counts = df["diagnosis"].value_counts().reset_index()
        diagnosis_counts.columns = ["diagnosis", "count"]
        fig = px.bar(diagnosis_counts, x="diagnosis", y="count")
        fig.update_layout(xaxis_title="", yaxis_title="Patients")
        st.plotly_chart(fig, width="stretch")

    with col2:
        st.subheader("Gender Distribution")
        gender_counts = df["gender"].value_counts().reset_index()
        gender_counts.columns = ["gender", "count"]
        fig = px.pie(gender_counts, names="gender", values="count")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Age Distribution")
    fig = px.histogram(df, x="age", nbins=20)
    fig.update_layout(xaxis_title="Age", yaxis_title="Patients")
    st.plotly_chart(fig, width="stretch")
