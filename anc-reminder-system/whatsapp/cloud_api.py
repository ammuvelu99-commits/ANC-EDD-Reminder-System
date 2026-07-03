import requests

from app.models import SendResult
from config.settings import Settings, get_settings
from whatsapp.base import WhatsAppSender


class WhatsAppCloudSender(WhatsAppSender):
    """Meta WhatsApp Cloud API sender.

    Important: For proactive reminders outside the 24-hour customer service window,
    use approved template messages. Plain text messages are suitable only where policy allows.
    """

    provider_name = "cloud_api"

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.url = (
            f"https://graph.facebook.com/{self.settings.WHATSAPP_CLOUD_API_VERSION}/"
            f"{self.settings.WHATSAPP_CLOUD_PHONE_NUMBER_ID}/messages"
        )

    def send_text(self, to: str, message: str) -> SendResult:
        headers = {
            "Authorization": f"Bearer {self.settings.WHATSAPP_CLOUD_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        if self.settings.WHATSAPP_CLOUD_USE_TEMPLATE:
            payload = {
                "messaging_product": "whatsapp",
                "to": self._clean_phone(to),
                "type": "template",
                "template": {
                    "name": self.settings.WHATSAPP_CLOUD_TEMPLATE_NAME,
                    "language": {"code": self.settings.WHATSAPP_CLOUD_TEMPLATE_LANG},
                },
            }
        else:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": self._clean_phone(to),
                "type": "text",
                "text": {"preview_url": False, "body": message},
            }

        try:
            response = requests.post(self.url, headers=headers, json=payload, timeout=30)
            data = response.json() if response.content else {}
            success = response.ok
            external_id = ""
            if success and data.get("messages"):
                external_id = data["messages"][0].get("id", "")
            return SendResult(
                recipient=to,
                provider=self.provider_name,
                success=success,
                status=str(response.status_code),
                external_id=external_id,
                error="" if success else str(data),
            )
        except Exception as exc:
            return SendResult(recipient=to, provider=self.provider_name, success=False, status="exception", error=str(exc))

    @staticmethod
    def _clean_phone(phone: str) -> str:
        return phone.replace("whatsapp:", "").replace("+", "").strip()
