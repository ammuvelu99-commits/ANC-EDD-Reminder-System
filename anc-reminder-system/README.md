# ANC EDD Reminder System

A complete Python automation project for PHC-level maternal healthcare reminder management.

The system reads ANC mother details from five Google Sheet worksheets, detects EDD and high-risk reminders, prevents duplicate same-day reminders, generates Excel/PDF reports, sends WhatsApp reminders, and exposes a FastAPI dashboard.

## Worksheets Supported

1. Athani PHC
2. C.T. Palayam PHC
3. Ennamangalam PHC
4. Bargur PHC
5. Osur PHC

## Reminder Rules

### Rule 1: EDD 10 Days Reminder

If `EDD` is exactly 10 days away, a reminder is generated.

Example:

- EDD: 25-08-2026
- Reminder date: 15-08-2026

Change `.env` to `REMINDER_MATCH_MODE=within` if you want reminders for all mothers whose EDD is within the next 10 days.

### Rule 2: High Risk / Heart Disease Repeat Reminder

If:

- `High Risk = Yes`, or
- `Heart Disease = Yes`, or
- `Risk Category` contains `High Risk`, `HRP`, or `Heart`

then reminders are repeated every 10 days until delivery. The interval can be changed in `.env`.

### Rule 3: Duplicate Prevention

The app stores reminder history in SQLite. It will not send the same reminder for the same mother, same rule, same recipient, on the same day.

## Main Features

- Google Sheets API integration
- Reads all five worksheets automatically
- Daily APScheduler automation
- FastAPI manual run endpoint
- WhatsApp Cloud API support
- Twilio WhatsApp API support
- Dry-run safe testing mode
- Excel report generation
- PDF report generation
- Dashboard API and HTML dashboard
- SQLite reminder history and audit logs
- Docker deployment
- Beginner-friendly code structure

## Folder Structure

```text
anc-reminder-system/
├── app/
│   ├── main.py
│   └── models.py
├── config/
│   ├── settings.py
│   └── logging_config.py
├── google_sheet/
│   ├── client.py
│   └── mapper.py
├── services/
│   ├── dashboard_service.py
│   ├── history_service.py
│   ├── reminder_engine.py
│   └── report_service.py
├── whatsapp/
│   ├── base.py
│   ├── cloud_api.py
│   ├── dispatcher.py
│   ├── message_templates.py
│   └── twilio_api.py
├── scheduler/
│   ├── jobs.py
│   └── runner.py
├── scripts/
│   ├── init_db.py
│   ├── run_once.py
│   └── generate_sample_data.py
├── data/
│   ├── sample_anc_mothers.csv
│   ├── sample_google_sheet.xlsx
│   └── sample_whatsapp_messages.md
├── reports/generated/
├── logs/
├── notebooks/
│   └── anc_reminder_project.ipynb
├── tests/
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── DEPLOYMENT.md
└── TESTING.md
```

## Setup - Windows

```powershell
cd anc-reminder-system
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python scripts\init_db.py
python scripts\run_once.py
uvicorn app.main:app --reload
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- Dashboard: `http://127.0.0.1:8000/dashboard/ui`

## Setup - Linux / Mac

```bash
cd anc-reminder-system
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/init_db.py
python scripts/run_once.py
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Google Sheets Setup

1. Create a Google Cloud project.
2. Enable Google Sheets API.
3. Create a Service Account.
4. Download the JSON key.
5. Save it as `credentials/google-service-account.json`.
6. Share your Google Sheet with the service account email as Viewer.
7. Put the spreadsheet ID in `.env`:

```env
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id_here
```

For your Google Sheet URL, the spreadsheet ID is the text between `/d/` and `/edit`.

## Expected Sheet Columns

The app accepts flexible column names, but these are recommended:

```text
District, Block, PHC, Village, Mother Name, Husband Name, Phone Number,
RCH ID, EDD, Risk Category, High Risk, Heart Disease, VHN Name,
VHN Mobile Number, Status, Remarks, Reminder Sent, Reminder Date
```

EDD can be in formats like:

- `25-08-2026`
- `25/08/2026`
- `2026-08-25`

## Run Manually

Dry-run mode:

```bash
python scripts/run_once.py
```

FastAPI manual run:

```bash
curl -X POST "http://127.0.0.1:8000/run-reminders?send=false"
```

Actual send with configured WhatsApp provider:

```bash
curl -X POST "http://127.0.0.1:8000/run-reminders?send=true"
```

## Daily Scheduler

In `.env`:

```env
ENABLE_SCHEDULER=true
SCHEDULE_TIME=08:00
```

Start FastAPI:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The job will run daily at the configured time.

## WhatsApp Cloud API Setup

Set:

```env
WHATSAPP_PROVIDER=cloud_api
WHATSAPP_CLOUD_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_CLOUD_ACCESS_TOKEN=your_access_token
WHATSAPP_TARGET_MODE=vhn
```

For production healthcare reminders, use approved WhatsApp message templates where required by WhatsApp policy. Configure:

```env
WHATSAPP_CLOUD_USE_TEMPLATE=true
WHATSAPP_CLOUD_TEMPLATE_NAME=anc_delivery_reminder
WHATSAPP_CLOUD_TEMPLATE_LANG=en_US
```

## Twilio WhatsApp Setup

For Twilio Sandbox testing:

```env
WHATSAPP_PROVIDER=twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
```

For production, replace `TWILIO_WHATSAPP_FROM` with your approved WhatsApp sender.

## WhatsApp Group Note

Direct native WhatsApp group messaging is not the same as sending to individual numbers. This project implements safe production broadcast routing using configured phone numbers: VHN, Medical Officer, Block Office, or a recipient list.

For actual multi-participant WhatsApp group style workflows, use the approved platform group/conversation feature available for your WhatsApp provider and confirm healthcare/privacy compliance before use.

## Reports

Generated reports are saved to:

```text
reports/generated/
```

Files:

- `anc_reminder_report_YYYY-MM-DD.xlsx`
- `anc_reminder_report_YYYY-MM-DD.pdf`

## Dashboard

JSON:

```text
GET /dashboard
```

HTML:

```text
GET /dashboard/ui
```

Shows:

- Total mothers
- EDD within 10 days
- High risk mothers
- Heart disease mothers
- Reminder sent today
- Pending reminders
- PHC-wise summary

## Privacy and Healthcare Safety

This app handles maternal health information. Before production use:

- Use HTTPS.
- Restrict server access.
- Do not commit `.env` or credentials.
- Use official WhatsApp Business messaging with compliant templates.
- Avoid sending sensitive diagnosis details to broad groups unless authorized.
- Keep audit logs secure.

## Customization

Common changes are in `.env`:

```env
REMINDER_WINDOW_DAYS=10
REMINDER_MATCH_MODE=exact
HRP_REPEAT_INTERVAL_DAYS=10
HEART_REPEAT_INTERVAL_DAYS=10
WHATSAPP_TARGET_MODE=vhn
SCHEDULE_TIME=08:00
```
