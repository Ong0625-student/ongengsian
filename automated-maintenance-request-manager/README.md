# Automated Maintenance Request Manager (Gradio + SQLite)

A simple, **beginner-friendly** implementation of **Project 3: Automated Maintenance Request Manager**.

## Components
- **Backend**: Python with a basic rule-based AI for categorization and priority. Optional LangChain + OpenAI for LLM classification.
- **Frontend**: Gradio.
- **Database**: SQLite with clear schema and seed data.
- **Version Control**: Ready to push to GitHub with a clear structure .

## Quick Start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# Initialize (creates tables + seeds demo data)
python db_init.py

# Run app
python app.py
```

Open the Gradio link shown in your terminal (e.g., http://127.0.0.1:7860).

## Optional
- **LLM classification**: `export OPENAI_API_KEY="sk-..."` (or set in your system env).
- **Email** (SMTP) configuration (optional; will fallback to console print):
```
SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, EMAIL_FROM
```
- **Calendar Event**: The app generates a `.ics` file for scheduled jobs you can add to your calendar.
- **Weather Preview**: Fetches daily weather for Kuala Lumpur on the scheduled date via Open‑Meteo (no key needed).

## Files
```
├── app.py                 # Gradio UI + main flow
├── ai.py                  # Categorization + priority logic (LLM optional)
├── db.py                  # SQLite helper
├── db_init.py             # Create tables + seed data
├── email_utils.py         # Email (SMTP/console fallback)
├── calendar_utils.py      # Create .ics calendar events
├── vector_search.py       # TF‑IDF similarity over solutions database
├── schema.sql             # Tables DDL
├── requirements.txt
├── README.md
├── maintenance.db         # Created after running db_init.py
├── uploads/               # User uploads saved here
└── data/
    └── sample_solutions.csv
```

## Demo Flow
1) Tenant selects their name/unit, types issue description, picks a preferred date, and (optionally) uploads a photo.
2) System categorizes + prioritizes, stores ticket, suggests similar solutions, and assigns a relevant vendor.
3) Generates an `.ics` event file if a date is chosen and shows weather forecast for that day (KL).
4) Sends email notifications (if SMTP configured; otherwise prints to console).

> Code is kept **basic** and heavily commented to be easy to read for beginners.



Using tool

Gmail API
Google Calender
LangChain
OpenAI API
