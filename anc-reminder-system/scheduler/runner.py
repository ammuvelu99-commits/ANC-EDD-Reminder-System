import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import Settings, get_settings
from scheduler.jobs import run_daily_job

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()


def start_scheduler(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    if not settings.ENABLE_SCHEDULER:
        logger.info("Scheduler disabled. Set ENABLE_SCHEDULER=true to enable daily automation.")
        return

    hour, minute = [int(x) for x in settings.SCHEDULE_TIME.split(":")]
    trigger = CronTrigger(hour=hour, minute=minute, timezone=settings.TIMEZONE)
    scheduler.add_job(
        run_daily_job,
        trigger=trigger,
        kwargs={"send_messages": True, "settings": settings},
        id="daily_anc_reminder",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.start()
    logger.info("Scheduler started at %s daily (%s).", settings.SCHEDULE_TIME, settings.TIMEZONE)


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
