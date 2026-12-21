import uuid

import pytest
from sqlalchemy import select

from app.core.errors import DomainError
from app.models.entities import LedgerEntry
from app.services.ledger.posting import post_transaction


@pytest.mark.asyncio
async def test_ledger_posting_is_idempotent_for_identical_retry(isolated_session_factory) -> None:
    reference_id = uuid.uuid4()
    key = f"test-capture:{uuid.uuid4()}"

    async with isolated_session_factory() as session:
        async with session.begin():
            first_id = await post_transaction(
                session,
                idempotency_key=key,
                reference_type="payment_capture",
                reference_id=reference_id,
                debit_account="provider_clearing",
                credit_account="customer_receivable",
                amount_uzs=25_000,
            )
            retry_id = await post_transaction(
                session,
                idempotency_key=key,
                reference_type="payment_capture",
                reference_id=reference_id,
                debit_account="provider_clearing",
                credit_account="customer_receivable",
                amount_uzs=25_000,
            )

            assert retry_id == first_id
            entries = (
                await session.scalars(
                    select(LedgerEntry).where(LedgerEntry.txn_id == first_id)
                )
            ).all()
            assert len(entries) == 2
            assert sum(entry.amount_uzs for entry in entries) == 50_000


@pytest.mark.asyncio
async def test_ledger_rejects_idempotency_key_reuse_with_different_amount(isolated_session_factory) -> None:
    reference_id = uuid.uuid4()
    key = f"test-conflict:{uuid.uuid4()}"

    async with isolated_session_factory() as session:
        async with session.begin():
            await post_transaction(
                session,
                idempotency_key=key,
                reference_type="payment_capture",
                reference_id=reference_id,
                debit_account="provider_clearing",
                credit_account="customer_receivable",
                amount_uzs=25_000,
            )
            with pytest.raises(DomainError) as error:
                await post_transaction(
                    session,
                    idempotency_key=key,
                    reference_type="payment_capture",
                    reference_id=reference_id,
                    debit_account="provider_clearing",
                    credit_account="customer_receivable",
                    amount_uzs=30_000,
                )

            assert error.value.code == "idempotency_conflict"


@pytest.mark.asyncio
async def test_ledger_rejects_non_positive_amount(isolated_session_factory) -> None:
    async with isolated_session_factory() as session:
        with pytest.raises(DomainError) as error:
            await post_transaction(
                session,
                idempotency_key=f"test-invalid:{uuid.uuid4()}",
                reference_type="payment_capture",
                reference_id=uuid.uuid4(),
                debit_account="provider_clearing",
                credit_account="customer_receivable",
                amount_uzs=0,
            )

    assert error.value.code == "invalid_amount"
