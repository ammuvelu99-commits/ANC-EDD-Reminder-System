import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from config.settings import get_settings


def setup_logging() -> None:
    settings = get_settings()
    Path(settings.LOGS_DIR).mkdir(parents=True, exist_ok=True)

    log_format = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    formatter = logging.Formatter(log_format)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    if not root_logger.handlers:
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        root_logger.addHandler(console)

        file_handler = RotatingFileHandler(
            Path(settings.LOGS_DIR) / "anc_reminder.log",
            maxBytes=2_000_000,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
