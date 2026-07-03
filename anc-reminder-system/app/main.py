from datetime import date
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse

from config.logging_config import setup_logging
from config.settings import get_settings
from google_sheet.client import GoogleSheetClient
from scheduler.jobs import get_today, run_daily_job
from scheduler.runner import shutdown_scheduler, start_scheduler
from services.dashboard_service import DashboardService
from services.history_service import ReminderHistoryService
from services.reminder_engine import ReminderEngine

setup_logging()
settings = get_settings()
app = FastAPI(title=settings.APP_NAME, version="1.0.0")


@app.on_event("startup")
def on_startup():
    start_scheduler(settings)


@app.on_event("shutdown")
def on_shutdown():
    shutdown_scheduler()


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


@app.post("/run-reminders")
def run_reminders(send: bool = Query(False, description="true sends via configured WhatsApp provider; false uses dry-run behavior")):
    return run_daily_job(send_messages=send, settings=settings)


@app.get("/dashboard")
def dashboard():
    today = get_today(settings)
    mothers = GoogleSheetClient(settings).read_all_mothers()
    history = ReminderHistoryService(settings)
    candidates = ReminderEngine(history, settings).find_candidates(mothers, today)
    return DashboardService(history, settings).build_summary(mothers, candidates, today).model_dump()


@app.get("/dashboard/ui", response_class=HTMLResponse)
def dashboard_ui():
    data = dashboard()
    rows = "".join(
        f"<tr><td>{x['phc']}</td><td>{x['total']}</td><td>{x['edd_within_10_days']}</td><td>{x['high_risk']}</td><td>{x['heart_disease']}</td></tr>"
        for x in data["phc_summary"]
    )
    return f"""
    <!doctype html>
    <html>
    <head>
        <title>ANC Reminder Dashboard</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 30px; background: #f5f7fb; }}
            .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
            .card {{ background: white; padding: 18px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }}
            .value {{ font-size: 32px; font-weight: bold; color: #1F4E78; }}
            table {{ width: 100%; border-collapse: collapse; background: white; margin-top: 20px; }}
            th, td {{ padding: 10px; border: 1px solid #ddd; text-align: left; }}
            th {{ background: #1F4E78; color: white; }}
        </style>
    </head>
    <body>
        <h1>ANC EDD Reminder Dashboard</h1>
        <div class="grid">
            <div class="card"><div>Total Mothers</div><div class="value">{data['total_mothers']}</div></div>
            <div class="card"><div>EDD within 10 Days</div><div class="value">{data['edd_within_10_days']}</div></div>
            <div class="card"><div>High Risk Mothers</div><div class="value">{data['high_risk_mothers']}</div></div>
            <div class="card"><div>Heart Disease Mothers</div><div class="value">{data['heart_disease_mothers']}</div></div>
            <div class="card"><div>Reminder Sent Today</div><div class="value">{data['reminder_sent_today']}</div></div>
            <div class="card"><div>Pending Reminders</div><div class="value">{data['pending_reminders']}</div></div>
        </div>
        <h2>PHC-wise Summary</h2>
        <table>
            <tr><th>PHC</th><th>Total</th><th>EDD within 10 Days</th><th>High Risk</th><th>Heart Disease</th></tr>
            {rows}
        </table>
    </body>
    </html>
    """


@app.get("/history")
def history(limit: int = 100):
    return ReminderHistoryService(settings).recent_history(limit)


@app.get("/reports/latest/{report_type}")
def latest_report(report_type: str):
    ext = "xlsx" if report_type.lower() == "excel" else "pdf"
    reports = sorted(Path(settings.REPORTS_DIR).glob(f"anc_reminder_report_*.{ext}"), reverse=True)
    if not reports:
        run_daily_job(send_messages=False, settings=settings)
        reports = sorted(Path(settings.REPORTS_DIR).glob(f"anc_reminder_report_*.{ext}"), reverse=True)
    return FileResponse(reports[0], filename=reports[0].name)
