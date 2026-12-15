from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
import uuid

import pytest

from app.telegram import bot as telegram_bot


class FakeResult:
    def __init__(self, items):
        self.items = items

    def scalars(self):
        return self

    def all(self):
        return self.items


class FakeSession:
    def __init__(self, matches=None):
        self.matches = matches or []
        self.execute_calls = 0
        self.added = []
        self.commit_calls = 0
        self.rollback_calls = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return False

    async def execute(self, _statement):
        self.execute_calls += 1
        return FakeResult(self.matches)

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.commit_calls += 1

    async def rollback(self):
        self.rollback_calls += 1


def make_message(*, sender_id=12345, contact_user_id=12345, phone="+998901234567"):
    return SimpleNamespace(
        contact=SimpleNamespace(user_id=contact_user_id, phone_number=phone),
        from_user=SimpleNamespace(id=sender_id),
        answer=AsyncMock(),
    )


@pytest.mark.asyncio
async def test_contact_registration_uses_one_lookup_and_replaces_keyboard(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message()

    await telegram_bot.verify_contact(message)

    assert session.execute_calls == 1
    assert session.commit_calls == 1
    assert len(session.added) == 2
    assert isinstance(session.added[0], telegram_bot.User)
    assert isinstance(session.added[1], telegram_bot.TelegramIdentity)
    assert session.added[1].telegram_user_id == 12345
    assert message.answer.await_count == 2
    assert "verifying" in message.answer.await_args_list[0].args[0].lower()
    assert message.answer.return_value.edit_text.await_count == 1
    assert "verified" in message.answer.return_value.edit_text.await_args.args[0].lower()
    # The persistent request_contact keyboard is replaced after successful verification.
    replacement = message.answer.await_args_list[1].kwargs["reply_markup"]
    assert isinstance(replacement, telegram_bot.ReplyKeyboardRemove)


@pytest.mark.asyncio
async def test_contact_update_rejects_phone_linked_to_another_user(monkeypatch):
    identity = telegram_bot.TelegramIdentity(
        user_id=uuid.uuid4(),
        telegram_user_id=67890,
        phone_number="+998901234567",
        phone_verified_at=datetime.now(timezone.utc),
    )
    session = FakeSession(matches=[identity])
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message(sender_id=12345, contact_user_id=12345)

    await telegram_bot.verify_contact(message)

    assert session.execute_calls == 1
    assert session.commit_calls == 0
    assert message.answer.await_count == 1
    assert message.answer.return_value.edit_text.await_count == 1
    assert "already linked" in message.answer.return_value.edit_text.await_args.args[0].lower()


@pytest.mark.asyncio
async def test_contact_from_another_telegram_user_is_rejected_before_database(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message(sender_id=12345, contact_user_id=67890)

    await telegram_bot.verify_contact(message)

    assert session.execute_calls == 0
    assert session.commit_calls == 0
    assert message.answer.await_count == 1
    assert "own telegram phone number" in message.answer.await_args.args[0].lower()


@pytest.mark.asyncio
async def test_existing_telegram_identity_updates_without_creating_another_user(monkeypatch):
    identity = telegram_bot.TelegramIdentity(
        user_id=uuid.uuid4(),
        telegram_user_id=12345,
        phone_number="+998900000000",
        phone_verified_at=datetime.now(timezone.utc),
    )
    session = FakeSession(matches=[identity])
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message(phone="+998901234567")

    await telegram_bot.verify_contact(message)

    assert session.execute_calls == 1
    assert session.commit_calls == 1
    assert session.added == []
    assert identity.phone_number == "+998901234567"
    assert message.answer.await_count == 2
    assert message.answer.return_value.edit_text.await_count == 1
    assert isinstance(
        message.answer.await_args_list[1].kwargs["reply_markup"],
        telegram_bot.ReplyKeyboardRemove,
    )


@pytest.mark.asyncio
async def test_empty_contact_phone_is_rejected_without_database_access(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message(phone="   ")

    await telegram_bot.verify_contact(message)

    assert session.execute_calls == 0
    assert session.commit_calls == 0
    assert message.answer.await_count == 1
    assert "did not provide a phone number" in message.answer.await_args.args[0].lower()


@pytest.mark.asyncio
async def test_database_error_is_reported_instead_of_silencing_the_bot(monkeypatch):
    session = FakeSession()
    session.execute = AsyncMock(side_effect=RuntimeError("database unavailable"))
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    message = make_message()

    await telegram_bot.verify_contact(message)

    assert message.answer.await_count == 1
    assert "verifying" in message.answer.await_args.args[0].lower()
    assert message.answer.return_value.edit_text.await_count == 1
    assert "could not verify" in message.answer.return_value.edit_text.await_args.args[0].lower()


@pytest.mark.asyncio
async def test_successful_contact_replaces_contact_button_with_mini_app_launcher(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(telegram_bot, "SessionLocal", lambda: session)
    monkeypatch.setattr(
        telegram_bot,
        "get_settings",
        lambda: SimpleNamespace(mini_app_url="https://game-topupper.onrender.com/uz/miniapp"),
    )
    message = make_message()

    await telegram_bot.verify_contact(message)

    assert message.answer.await_count == 2
    launcher = message.answer.await_args_list[1].kwargs["reply_markup"]
    button = launcher.keyboard[0][0]
    assert button.text == telegram_bot.TEXT["uz"]["open"]
    assert button.web_app.url == "https://game-topupper.onrender.com/uz/miniapp"
    assert button.request_contact is None


def test_mini_app_reply_keyboard_is_not_a_contact_request(monkeypatch):
    monkeypatch.setattr(
        telegram_bot,
        "get_settings",
        lambda: SimpleNamespace(mini_app_url="https://game-topupper.onrender.com/uz/miniapp"),
    )

    keyboard = telegram_bot._mini_app_reply_keyboard("en")

    assert isinstance(keyboard, telegram_bot.ReplyKeyboardMarkup)
    button = keyboard.keyboard[0][0]
    assert button.web_app.url == "https://game-topupper.onrender.com/uz/miniapp"
    assert button.request_contact is None


@pytest.mark.asyncio
async def test_start_for_registered_user_shows_mini_app_instead_of_contact_request(monkeypatch):
    identity = SimpleNamespace(user_id=uuid.uuid4())
    user = SimpleNamespace(preferred_language="en")

    class Result:
        def scalars(self):
            return self

        def first(self):
            return identity

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        async def execute(self, _statement):
            return Result()

        async def get(self, model, user_id):
            assert model is telegram_bot.User
            assert user_id == identity.user_id
            return user

    monkeypatch.setattr(telegram_bot, "SessionLocal", Session)
    monkeypatch.setattr(
        telegram_bot,
        "get_settings",
        lambda: SimpleNamespace(mini_app_url="https://game-topupper.onrender.com/uz/miniapp"),
    )
    message = SimpleNamespace(from_user=SimpleNamespace(id=12345), answer=AsyncMock())

    await telegram_bot.start(message)

    assert message.answer.await_count == 2
    launcher = message.answer.await_args_list[1].kwargs["reply_markup"]
    button = launcher.keyboard[0][0]
    assert button.web_app.url == "https://game-topupper.onrender.com/uz/miniapp"
    assert button.request_contact is None


@pytest.mark.asyncio
async def test_start_for_unregistered_user_requests_contact(monkeypatch):
    class Result:
        def scalars(self):
            return self

        def first(self):
            return None

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        async def execute(self, _statement):
            return Result()

    monkeypatch.setattr(telegram_bot, "SessionLocal", Session)
    message = SimpleNamespace(from_user=SimpleNamespace(id=12345), answer=AsyncMock())

    await telegram_bot.start(message)

    assert message.answer.await_count == 1
    keyboard = message.answer.await_args.kwargs["reply_markup"]
    button = keyboard.keyboard[0][0]
    assert button.request_contact is True


@pytest.mark.asyncio
async def test_telegram_login_challenge_can_only_be_claimed_once():
    claims = {}

    class FakeRedis:
        async def set(self, key, value, *, ex, nx):
            assert ex > 0
            assert nx is True
            if key in claims:
                return None
            claims[key] = value
            return True

    redis = FakeRedis()
    key = "game-topup:telegram-login:challenge-hash"

    assert await telegram_bot._claim_login_challenge(redis, key, 12345, 300) is True
    assert await telegram_bot._claim_login_challenge(redis, key, 12345, 300) is False
    assert await telegram_bot._claim_login_challenge(redis, key, 67890, 300) is False
    assert claims[key + ":claimed"] == "12345"
