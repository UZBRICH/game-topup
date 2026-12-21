import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import DomainError
from app.models.entities import Order, Payment
from app.services.orders.state import validate_order_transition


SUPPORTED_PROVIDERS = frozenset({"click", "payme", "paynet"})


async def create_payment_attempt(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    provider: str,
    idempotency_key: str,
) -> Payment:
    """Create a local pending payment attempt for an owned order.

    This function does not contact a provider or confirm that money was received.
    The caller owns the database transaction. Provider adapters and live routes must
    remain disabled until merchant onboarding and sandbox verification are complete.
    """
    provider = provider.strip().lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise DomainError("unsupported_payment_provider", "Unsupported payment provider")
    if not idempotency_key or len(idempotency_key) > 120 or not idempotency_key.strip():
        raise DomainError("invalid_idempotency_key", "A valid payment idempotency key is required")

    order = await session.scalar(
        select(Order)
        .where(Order.id == order_id, Order.user_id == user_id)
        .with_for_update()
    )
    if order is None:
        raise DomainError("order_not_found", "Order was not found", status_code=404)
    if order.total_uzs <= 0:
        raise DomainError("invalid_order_amount", "Order amount must be positive")
    if order.status not in {"created", "awaiting_payment"}:
        raise DomainError("order_not_payable", "This order cannot accept a payment attempt", 409)

    existing = await session.scalar(
        select(Payment).where(
            Payment.order_id == order.id,
            Payment.idempotency_key == idempotency_key,
        )
    )
    if existing is not None:
        if existing.provider != provider or existing.amount_uzs != order.total_uzs:
            raise DomainError(
                "idempotency_conflict",
                "The payment idempotency key was already used for different payment data",
                status_code=409,
            )
        return existing

    pending = await session.scalar(
        select(Payment)
        .where(Payment.order_id == order.id, Payment.status == "pending")
        .with_for_update()
    )
    if pending is not None:
        raise DomainError(
            "payment_attempt_in_progress",
            "An existing payment attempt must be resolved before starting another",
            status_code=409,
        )

    payment = Payment(
        order_id=order.id,
        provider=provider,
        status="pending",
        amount_uzs=order.total_uzs,
        idempotency_key=idempotency_key,
    )
    session.add(payment)
    if order.status == "created":
        validate_order_transition(order.status, "awaiting_payment")
        order.status = "awaiting_payment"
    await session.flush()
    return payment
