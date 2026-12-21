import uuid

import pytest

from app.core.errors import DomainError
from app.models.entities import Order, User
from app.services.payments.intents import create_payment_attempt


async def create_test_order(session, *, total_uzs: int = 42_000) -> tuple[User, Order]:
    user = User(preferred_language="uz")
    session.add(user)
    await session.flush()
    order = Order(
        user_id=user.id,
        idempotency_key=f"test-order:{uuid.uuid4()}",
        status="created",
        total_uzs=total_uzs,
    )
    session.add(order)
    await session.flush()
    return user, order


@pytest.mark.asyncio
async def test_payment_attempt_uses_server_order_amount_and_is_idempotent(isolated_session_factory) -> None:
    async with isolated_session_factory() as session:
        async with session.begin():
            user, order = await create_test_order(session)
            key = f"test-payment:{uuid.uuid4()}"

            first = await create_payment_attempt(
                session,
                user_id=user.id,
                order_id=order.id,
                provider="click",
                idempotency_key=key,
            )
            retry = await create_payment_attempt(
                session,
                user_id=user.id,
                order_id=order.id,
                provider="click",
                idempotency_key=key,
            )

            assert first.id == retry.id
            assert first.amount_uzs == 42_000
            assert first.status == "pending"
            assert order.status == "awaiting_payment"


@pytest.mark.asyncio
async def test_payment_attempt_blocks_a_second_pending_attempt(isolated_session_factory) -> None:
    async with isolated_session_factory() as session:
        async with session.begin():
            user, order = await create_test_order(session)
            await create_payment_attempt(
                session,
                user_id=user.id,
                order_id=order.id,
                provider="click",
                idempotency_key=f"first:{uuid.uuid4()}",
            )

            with pytest.raises(DomainError) as error:
                await create_payment_attempt(
                    session,
                    user_id=user.id,
                    order_id=order.id,
                    provider="payme",
                    idempotency_key=f"second:{uuid.uuid4()}",
                )

            assert error.value.code == "payment_attempt_in_progress"


@pytest.mark.asyncio
async def test_payment_attempt_cannot_be_created_for_another_users_order(isolated_session_factory) -> None:
    async with isolated_session_factory() as session:
        async with session.begin():
            owner, order = await create_test_order(session)
            stranger = User(preferred_language="en")
            session.add(stranger)
            await session.flush()

            with pytest.raises(DomainError) as error:
                await create_payment_attempt(
                    session,
                    user_id=stranger.id,
                    order_id=order.id,
                    provider="click",
                    idempotency_key=f"unauthorized:{uuid.uuid4()}",
                )

            assert error.value.code == "order_not_found"



@pytest.mark.asyncio
async def test_idempotent_retry_returns_original_attempt_after_order_progresses(
    isolated_session_factory,
) -> None:
    async with isolated_session_factory() as session:
        async with session.begin():
            user, order = await create_test_order(session)
            key = f"completed-retry:{uuid.uuid4()}"
            original = await create_payment_attempt(
                session,
                user_id=user.id,
                order_id=order.id,
                provider="click",
                idempotency_key=key,
            )
            order.status = "paid"

            retry = await create_payment_attempt(
                session,
                user_id=user.id,
                order_id=order.id,
                provider="click",
                idempotency_key=key,
            )

            assert retry.id == original.id
