import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from app.models import SendResult
from config.settings import Settings, get_settings


class ReminderHistoryService:
    """SQLite-backed reminder history to prevent duplicates and keep audit logs."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.db_path = Path(self.settings.DATABASE_FILE)
        self.init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reminder_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rch_id TEXT NOT NULL,
                    mother_name TEXT,
                    phc TEXT,
                    village TEXT,
                    rule_type TEXT NOT NULL,
                    risk_type TEXT,
                    edd TEXT,
                    reminder_date TEXT NOT NULL,
                    recipient TEXT,
                    provider TEXT,
                    whatsapp_status TEXT,
                    success INTEGER DEFAULT 0,
                    external_id TEXT,
                    error TEXT,
                    message TEXT,
                    created_at TEXT NOT NULL,
                    UNIQUE(rch_id, rule_type, reminder_date, recipient)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS app_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level TEXT,
                    event TEXT,
                    details TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def was_sent_today(self, rch_id: str, rule_type: str, recipient: str, today: date) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id FROM reminder_history
                WHERE rch_id = ? AND rule_type = ? AND reminder_date = ? AND recipient = ? AND success = 1
                LIMIT 1
                """,
                (rch_id, rule_type, today.isoformat(), recipient),
            ).fetchone()
            return row is not None

    def last_sent_date(self, rch_id: str, rule_type: str) -> Optional[date]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT reminder_date FROM reminder_history
                WHERE rch_id = ? AND rule_type = ? AND success = 1
                ORDER BY reminder_date DESC LIMIT 1
                """,
                (rch_id, rule_type),
            ).fetchone()
        return date.fromisoformat(row["reminder_date"]) if row else None

    def save_result(self, candidate, recipient: str, result: SendResult, message: str) -> None:
        mother = candidate.mother
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO reminder_history
                (rch_id, mother_name, phc, village, rule_type, risk_type, edd, reminder_date,
                 recipient, provider, whatsapp_status, success, external_id, error, message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mother.rch_id,
                    mother.mother_name,
                    mother.phc,
                    mother.village,
                    candidate.rule_type,
                    candidate.risk_type,
                    mother.edd.isoformat() if mother.edd else "",
                    candidate.reminder_date.isoformat(),
                    recipient,
                    result.provider,
                    result.status,
                    int(result.success),
                    result.external_id,
                    result.error,
                    message,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            conn.commit()

    def log_event(self, level: str, event: str, details: str = "") -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO app_logs(level, event, details, created_at) VALUES (?, ?, ?, ?)",
                (level, event, details, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()

    def sent_count_on(self, on_date: date) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM reminder_history WHERE reminder_date = ? AND success = 1",
                (on_date.isoformat(),),
            ).fetchone()
            return int(row["c"] or 0)

    def recent_history(self, limit: int = 100) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM reminder_history ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
