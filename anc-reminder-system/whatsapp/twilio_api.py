from app.models import SendResult
from config.settings import Settings, get_settings
from whatsapp.base import WhatsAppSender


class TwilioWhatsAppSender(WhatsAppSender):
    """Twilio WhatsApp sender.

    Works with Twilio Sandbox for testing and a WhatsApp-enabled Twilio sender in production.
    """

    provider_name = "twilio"

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def send_text(self, to: str, message: str) -> SendResult:
        try:
            from twilio.rest import Client

            client = Client(self.settings.TWILIO_ACCOUNT_SID, self.settings.TWILIO_AUTH_TOKEN)
            to_addr = to if to.startswith("whatsapp:") else f"whatsapp:{to}"

            if self.settings.TWILIO_USE_CONTENT_TEMPLATE and self.settings.TWILIO_CONTENT_SID:
                msg = client.messages.create(
                    from_=self.settings.TWILIO_WHATSAPP_FROM,
                    to=to_addr,
                    content_sid=self.settings.TWILIO_CONTENT_SID,
                )
            else:
                msg = client.messages.create(
                    from_=self.settings.TWILIO_WHATSAPP_FROM,
                    to=to_addr,
                    body=message,
                )
            return SendResult(
                recipient=to,
                provider=self.provider_name,
                success=True,
                status=getattr(msg, "status", "queued"),
                external_id=getattr(msg, "sid", ""),
            )
        except Exception as exc:
            return SendResult(recipient=to, provider=self.provider_name, success=False, status="exception", error=str(exc))
