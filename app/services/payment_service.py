from dataclasses import dataclass
from decimal import Decimal
import secrets

from app.models import PaymentStatus


@dataclass(frozen=True)
class PaymentResult:
    status: PaymentStatus
    transaction_reference: str


def process_mock_payment(outcome: str) -> PaymentResult:
    allowed = {status.value for status in PaymentStatus}
    status = outcome if outcome in allowed else PaymentStatus.FAILED.value
    return PaymentResult(
        status=PaymentStatus(status),
        transaction_reference=f"MOCK-{secrets.token_hex(6).upper()}",
    )


def amount_for_mode(total: Decimal, mode: str, partial_percent: Decimal) -> Decimal:
    if mode == "partial":
        return (total * partial_percent / Decimal("100")).quantize(Decimal("0.01"))
    return total
