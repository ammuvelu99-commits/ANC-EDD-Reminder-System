# Deployment Guide

## 1. Windows Deployment

```powershell
cd anc-reminder-system
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python scripts\init_db.py
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Use Windows Task Scheduler if you do not want the FastAPI scheduler:

- Program: `.venv\Scripts\python.exe`
- Arguments: `scripts\run_once.py`
- Start in: project folder
- Trigger: Daily at 08:00 AM

## 2. Linux Server Deployment

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip
cd anc-reminder-system
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/init_db.py
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Linux Cron Option

```bash
crontab -e
```

Add:

```cron
0 8 * * * cd /path/to/anc-reminder-system && /path/to/anc-reminder-system/.venv/bin/python scripts/run_once.py >> logs/cron.log 2>&1
```

## 3. Docker Deployment

```bash
docker build -t anc-reminder-system .
docker run -p 8000:8000 --env-file .env -v $(pwd)/reports:/app/reports -v $(pwd)/logs:/app/logs anc-reminder-system
```

## 4. Docker Compose

```bash
docker compose up --build
```

## 5. Render Deployment

1. Push the project to GitHub.
2. Create a new Render Web Service.
3. Runtime: Docker.
4. Add environment variables from `.env`.
5. Add Google service account JSON as a secret file or mount it securely.
6. Start command is handled by Dockerfile.

Recommended Render environment variables:

```env
ENABLE_SCHEDULER=true
SCHEDULE_TIME=08:00
WHATSAPP_PROVIDER=dry_run
```

Switch to `cloud_api` or `twilio` only after successful testing.

## 6. Railway Deployment

1. Create a Railway project.
2. Connect GitHub repository.
3. Use Dockerfile deployment.
4. Add environment variables.
5. Add persistent volume for `reports/`, `logs/`, and `anc_reminders.db` if required.

## 7. Production Checklist

- Use HTTPS.
- Keep `.env` private.
- Keep service account JSON private.
- Share Google Sheet with service account email.
- Use approved WhatsApp templates for proactive messages.
- Configure scheduler carefully to avoid duplicate deployments running at the same time.
- Back up `anc_reminders.db`.
- Review health data privacy rules before sending sensitive information.
