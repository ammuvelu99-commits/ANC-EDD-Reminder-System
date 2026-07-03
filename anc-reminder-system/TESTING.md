# Testing Guide

## 1. Safe Dry Run

The default `.env.example` uses:

```env
WHATSAPP_PROVIDER=dry_run
DEMO_TODAY=2026-07-03
```

Run:

```bash
python scripts/run_once.py
```

You should see WhatsApp messages printed in the terminal. No real message is sent.

## 2. FastAPI Test

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Run:

```text
POST /run-reminders?send=false
GET /dashboard
GET /dashboard/ui
GET /history
GET /reports/latest/excel
GET /reports/latest/pdf
```

## 3. Unit Tests

```bash
pytest -q
```

## 4. Google Sheet Test

1. Copy the sample workbook structure into Google Sheets.
2. Add Service Account credentials.
3. Share the sheet with the service account email.
4. Put the spreadsheet ID into `.env`.
5. Run:

```bash
python scripts/run_once.py
```

## 5. Duplicate Reminder Test

Run the same command twice on the same day:

```bash
python scripts/run_once.py
python scripts/run_once.py
```

The second run should skip already-sent duplicate records for the same mother/rule/recipient/date.

## 6. WhatsApp Cloud API Test

Use dry-run first. Then set:

```env
WHATSAPP_PROVIDER=cloud_api
WHATSAPP_CLOUD_PHONE_NUMBER_ID=...
WHATSAPP_CLOUD_ACCESS_TOKEN=...
DEFAULT_RECIPIENTS=+91xxxxxxxxxx
WHATSAPP_TARGET_MODE=broadcast
```

Run:

```bash
python scripts/run_once.py
```

## 7. Twilio Sandbox Test

1. Join Twilio WhatsApp Sandbox from your test mobile.
2. Set Twilio variables in `.env`.
3. Use `WHATSAPP_PROVIDER=twilio`.
4. Run:

```bash
python scripts/run_once.py
```
