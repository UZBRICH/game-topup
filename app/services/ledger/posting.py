import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import DomainError
from app.models.entities import LedgerEntry, LedgerTransaction


ALLOWED_ACCOUNTS = {
    "provider_clearing",
    "bank",
    "promo_discount",
    "revenue_gross",
    "supplier_cost",
    "supplier_payable",
    "refunds",
    "customer_receivable",
}


async def post_transaction(
    session: AsyncSession,
    *,
    idempotency_key: str,
    reference_type: str,
    reference_id: uuid.UUID,
    debit_account: str,
    credit_account: str,
    amount_uzs: int,
) -> uuid.UUID:
    """Post a balanced ledger pair once, safely handling retries.

    The caller owns the surrounding database transaction and must commit or roll it
    back. Reusing an idempotency key with identical transaction data returns the
    original transaction ID; reusing it for different data is rejected.
    """
    if not idempotency_key or len(idempotency_key) > 160 or not idempotency_key.strip():
        raise DomainError("invalid_idempotency_key", "A valid ledger idempotency key is required")
    if amount_uzs <= 0:
        raise DomainError("invalid_amount", "Ledger amount must be positive")
    if (
        debit_account not in ALLOWED_ACCOUNTS
        or credit_account not in ALLOWED_ACCOUNTS
        or debit_account == credit_account
    ):
        raise DomainError("invalid_account", "Invalid ledger account pair")

    txn_id = uuid.uuid4()
    statement = (
        insert(LedgerTransaction)
        .values(
            id=txn_id,
            idempotency_key=idempotency_key,
            ref_type=reference_type,
            ref_id=reference_id,
        )
        .on_conflict_do_nothing(index_elements=[LedgerTransaction.idempotency_key])
        .returning(LedgerTransaction.id)
    )
    inserted_id = (await session.execute(statement)).scalar_one_or_none()

    if inserted_id is None:
        existing = await session.scalar(
            select(LedgerTransaction)
            .where(LedgerTransaction.idempotency_key == idempotency_key)
            .with_for_update()
        )
        if existing is None:
            raise DomainError(
                "ledger_retry_required",
                "Ledger transaction could not be confirmed; retry safely",
                status_code=503,
            )
        existing_rows = (
            await session.execute(
                select(LedgerEntry.account, LedgerEntry.direction, LedgerEntry.amount_uzs)
                .where(LedgerEntry.txn_id == existing.id)
            )
        ).all()
        expected = sorted(
            [
                (debit_account, "debit", amount_uzs),
                (credit_account, "credit", amount_uzs),
            ]
        )
        actual = sorted((row.account, row.direction, row.amount_uzs) for row in existing_rows)
        if (
            existing.ref_type != reference_type
            or existing.ref_id != reference_id
            or actual != expected
        ):
            raise DomainError(
                "idempotency_conflict",
                "The ledger idempotency key was already used for different transaction data",
                status_code=409,
            )
        return existing.id

    common = {
        "txn_id": inserted_id,
        "amount_uzs": amount_uzs,
        "currency": "UZS",
        "ref_type": reference_type,
        "ref_id": reference_id,
    }
    session.add_all(
        [
            LedgerEntry(**common, account=debit_account, direction="debit"),
            LedgerEntry(**common, account=credit_account, direction="credit"),
        ]
    )
    await session.flush()
    return inserted_id
