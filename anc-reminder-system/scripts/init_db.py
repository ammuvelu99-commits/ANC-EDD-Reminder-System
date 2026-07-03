from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.history_service import ReminderHistoryService

if __name__ == "__main__":
    ReminderHistoryService().init_db()
    print("Database initialized successfully.")
