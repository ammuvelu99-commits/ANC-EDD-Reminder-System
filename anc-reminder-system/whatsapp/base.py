from abc import ABC, abstractmethod
from datetime import datetime

from app.models import SendResult


class WhatsAppSender(ABC):
    provider_name = "base"

    @abstractmethod
    def send_text(self, to: str, message: str) -> SendResult:
        raise NotImplementedError


class DryRunWhatsAppSender(WhatsAppSender):
    provider_name = "dry_run"

    def send_text(self, to: str, message: str) -> SendResult:
        print("\n--- DRY RUN WHATSAPP MESSAGE ---")
        print(f"To: {to}")
        print(message)
        print("--- END ---\n")
        return SendResult(
            recipient=to,
            provider=self.provider_name,
            success=True,
            status="dry_run_success",
            external_id=f"dry-run-{datetime.now().timestamp()}",
        )
