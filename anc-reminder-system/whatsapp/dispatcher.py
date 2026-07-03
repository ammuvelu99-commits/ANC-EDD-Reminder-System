from app.models import ReminderCandidate
from config.settings import Settings, get_settings
from whatsapp.base import DryRunWhatsAppSender, WhatsAppSender
from whatsapp.cloud_api import WhatsAppCloudSender
from whatsapp.twilio_api import TwilioWhatsAppSender


def build_sender(settings: Settings | None = None) -> WhatsAppSender:
    settings = settings or get_settings()
    provider = settings.WHATSAPP_PROVIDER.lower().strip()
    if provider == "cloud_api":
        return WhatsAppCloudSender(settings)
    if provider == "twilio":
        return TwilioWhatsAppSender(settings)
    return DryRunWhatsAppSender()


def resolve_recipients(candidate: ReminderCandidate, settings: Settings | None = None) -> list[str]:
    settings = settings or get_settings()
    mode = settings.WHATSAPP_TARGET_MODE.lower().strip()
    recipients: list[str] = []

    if mode == "vhn" and candidate.mother.vhn_mobile_number:
        recipients.append(candidate.mother.vhn_mobile_number)
    elif mode == "medical_officer" and settings.MEDICAL_OFFICER_WHATSAPP:
        recipients.append(settings.MEDICAL_OFFICER_WHATSAPP)
    elif mode == "block_office" and settings.BLOCK_OFFICE_WHATSAPP:
        recipients.append(settings.BLOCK_OFFICE_WHATSAPP)
    elif mode == "broadcast":
        recipients.extend(settings.default_recipients)
        if candidate.mother.vhn_mobile_number:
            recipients.append(candidate.mother.vhn_mobile_number)

    if not recipients:
        recipients.extend(settings.default_recipients)

    # De-duplicate while preserving order.
    unique = []
    for phone in recipients:
        cleaned = str(phone).strip()
        if cleaned and cleaned not in unique:
            unique.append(cleaned)
    return unique
