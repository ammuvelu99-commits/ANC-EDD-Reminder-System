from datetime import date
from typing import Iterable, List

from app.models import MotherRecord, ReminderCandidate
from config.settings import Settings, get_settings
from google_sheet.mapper import truthy
from services.history_service import ReminderHistoryService
from whatsapp.message_templates import build_anc_message


class ReminderEngine:
    def __init__(self, history: ReminderHistoryService, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.history = history

    def find_candidates(self, mothers: Iterable[MotherRecord], today: date) -> List[ReminderCandidate]:
        candidates: list[ReminderCandidate] = []
        for mother in mothers:
            if not mother.edd:
                continue
            if str(mother.status).strip().lower() in self.settings.skip_statuses:
                continue

            days_remaining = (mother.edd - today).days
            if days_remaining < 0:
                continue

            # Rule 1: EDD reminder.
            if self._matches_edd_rule(days_remaining):
                candidates.append(
                    self._candidate(mother, "EDD_10_DAYS", mother.risk_category or "EDD due soon", days_remaining, today)
                )

            # Rule 2: Repeating HRP reminder.
            if truthy(mother.high_risk) or "high" in str(mother.risk_category).lower() or "hrp" in str(mother.risk_category).lower():
                if self._due_for_repeat(mother.rch_id, "HRP_REPEAT", today, self.settings.HRP_REPEAT_INTERVAL_DAYS):
                    candidates.append(self._candidate(mother, "HRP_REPEAT", "High Risk Pregnancy", days_remaining, today))

            # Rule 2: Repeating Heart Disease reminder.
            if truthy(mother.heart_disease) or "heart" in str(mother.risk_category).lower():
                if self._due_for_repeat(mother.rch_id, "HEART_DISEASE_REPEAT", today, self.settings.HEART_REPEAT_INTERVAL_DAYS):
                    candidates.append(self._candidate(mother, "HEART_DISEASE_REPEAT", "Heart Disease", days_remaining, today))
        return candidates

    def _matches_edd_rule(self, days_remaining: int) -> bool:
        if self.settings.REMINDER_MATCH_MODE.lower() == "within":
            return 0 <= days_remaining <= self.settings.REMINDER_WINDOW_DAYS
        return days_remaining == self.settings.REMINDER_WINDOW_DAYS

    def _due_for_repeat(self, rch_id: str, rule_type: str, today: date, interval_days: int) -> bool:
        last = self.history.last_sent_date(rch_id, rule_type)
        if last is None:
            return True
        return (today - last).days >= interval_days

    @staticmethod
    def _candidate(mother: MotherRecord, rule_type: str, risk_type: str, days_remaining: int, today: date) -> ReminderCandidate:
        candidate = ReminderCandidate(
            mother=mother,
            rule_type=rule_type,
            risk_type=risk_type,
            days_remaining=days_remaining,
            reminder_date=today,
        )
        candidate.message = build_anc_message(candidate)
        return candidate
