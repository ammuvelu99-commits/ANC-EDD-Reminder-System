from datetime import date, timedelta

from app.models import MotherRecord
from config.settings import Settings
from services.history_service import ReminderHistoryService
from services.reminder_engine import ReminderEngine


def test_exact_10_day_edd_rule(tmp_path):
    settings = Settings(DATABASE_FILE=str(tmp_path / "test.db"), REMINDER_MATCH_MODE="exact")
    history = ReminderHistoryService(settings)
    mother = MotherRecord(
        phc="Athani PHC",
        mother_name="Lakshmi",
        rch_id="RCH001",
        edd=date(2026, 8, 25),
        high_risk="No",
        heart_disease="No",
        status="Active",
    )
    engine = ReminderEngine(history, settings)
    result = engine.find_candidates([mother], date(2026, 8, 15))
    assert len(result) == 1
    assert result[0].rule_type == "EDD_10_DAYS"


def test_hrp_repeat_generates_candidate(tmp_path):
    settings = Settings(DATABASE_FILE=str(tmp_path / "test.db"))
    history = ReminderHistoryService(settings)
    mother = MotherRecord(
        phc="Athani PHC",
        mother_name="Kavitha",
        rch_id="RCH002",
        edd=date.today() + timedelta(days=40),
        high_risk="Yes",
        heart_disease="No",
        status="Active",
    )
    engine = ReminderEngine(history, settings)
    result = engine.find_candidates([mother], date.today())
    assert any(c.rule_type == "HRP_REPEAT" for c in result)
