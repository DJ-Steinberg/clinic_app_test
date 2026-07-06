# Clinic Patient Manager

A simple Streamlit app for a medical clinic where physicians can manage patient
records. Built as a practice assignment for AI-assisted development.

## Features

- **Dashboard** — total patients, average age, and diagnosis / gender / age
  distributions, with filters by diagnosis, physician, and visit date.
- **New Patient** — sign-up form to register a patient into the database.
- **Patient Records** — view all, add, edit, and delete patients (full CRUD).

All data is stored in a local SQLite database and is **fully synthetic** — no
real patient data is used. The database is created and seeded automatically the
first time the app runs.

## Project structure

| File                 | Responsibility                                  |
| -------------------- | ----------------------------------------------- |
| `app.py`             | Streamlit UI and page navigation (entry point)  |
| `database.py`        | SQLite connection and schema                    |
| `crud.py`            | Create / read / update / delete operations      |
| `synthetic_data.py`  | Generates synthetic patients for the demo       |
| `dashboard.py`       | Dashboard metrics and charts                    |

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, select this repo, and set the main file to `app.py`.
4. Deploy. The synthetic database is generated automatically on first load.
