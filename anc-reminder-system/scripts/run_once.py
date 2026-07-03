from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pprint import pprint

from config.logging_config import setup_logging
from scheduler.jobs import run_daily_job


if __name__ == "__main__":
    setup_logging()
    result = run_daily_job(send_messages=False)
    pprint(result)
