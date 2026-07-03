import logging
from datetime import date, datetime
from pathlib import Path

from config.settings import Settings, get_settings
from google_sheet.client import GoogleSheetClient
from services.dashboard_service import DashboardService
from services.history_service import ReminderHistoryService
from services.reminder_engine import ReminderEngine
from services.report_service import ReportService
from whatsapp.dispatcher import build_sender, resolve_recipients
from whatsapp.base import DryRunWhatsAppSender

logger = logging.getLogger(__name__)


def get_today(settings: Settings | None = None) -> date:
    settings = settings or get_settings()
    if settings.DEMO_TODAY:
        return date.fromisoformat(settings.DEMO_TODAY)
    return datetime.now().date()


def run_daily_job(send_messages: bool = True, settings: Settings | None = None) -> dict:
    settings = settings or get_settings()
    today = get_today(settings)
    history = ReminderHistoryService(settings)
    sheet_client = GoogleSheetClient(settings)
    mothers = sheet_client.read_all_mothers()

    engine = ReminderEngine(history, settings)
    candidates = engine.find_candidates(mothers, today)

    sender = build_sender(settings) if send_messages else DryRunWhatsAppSender()
    sent_results = []

    for candidate in candidates:
        recipients = resolve_recipients(candidate, settings)
        candidate.recipients = recipients
        if not recipients:
            history.log_event("WARNING", "NO_RECIPIENT", f"No recipient for {candidate.mother.rch_id}")
            continue

        for recipient in recipients:
            if history.was_sent_today(candidate.mother.rch_id, candidate.rule_type, recipient, today):
                sent_results.append({"rch_id": candidate.mother.rch_id, "recipient": recipient, "status": "duplicate_skipped"})
                continue
            result = sender.send_text(recipient, candidate.message)
            history.save_result(candidate, recipient, result, candidate.message)
            sent_results.append(result.model_dump())

    report_service = ReportService(settings)
    excel_path = report_service.generate_excel(candidates, today)
    pdf_path = report_service.generate_pdf(candidates, today)

    dashboard = DashboardService(history, settings).build_summary(mothers, candidates, today)
    logger.info("Daily ANC reminder job completed. candidates=%s", len(candidates))

    return {
        "date": today.isoformat(),
        "total_mothers": len(mothers),
        "candidate_count": len(candidates),
        "sent_results": sent_results,
        "excel_report": str(Path(excel_path)),
        "pdf_report": str(Path(pdf_path)),
        "dashboard": dashboard.model_dump(),
    }
