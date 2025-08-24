from datetime import datetime
from typing import Any, Dict, Optional


def build_and_record_summary(
    record_property,
    *,
    email: str,
    subscription_status: Any,
    tariff_index: int,
    tariff_text: str,
    card_key: str,
    card_scheme: Optional[str],
    onboarding_info: Optional[Dict] = None,
    promo: Optional[Any] = None,
    purchased_at: Optional[str] = None,
) -> None:
    """
    Собирает итоговую сводку и пишет её через pytest record_property("summary", ...).
    """
    if purchased_at is None:
        purchased_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    summary = {
        "user": {"email": email},
        "subscription": {"status": subscription_status},
        "tariff": {"index": tariff_index, "text": tariff_text},
        "card": {"key": card_key, "scheme": card_scheme},
        "promo": promo,
        "onboarding": onboarding_info if isinstance(onboarding_info, dict) else {},
        "purchased_at": purchased_at,
    }

    record_property("summary", summary)
