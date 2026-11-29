import logging

import pytest

from app.core.logging import RedactingFilter


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("token=abcsdef", "token=[REDACTED]"),
        ("password:\\"correct horse\\"", "password:[REDACTED]"),
        ("API_KEY = abc123&next=value", "API_KEY = [REDACTED]&next=value"),
        ("secret=one;other=two", "secret=[REDACTED];other=two"),
        ("ordinary=value", "ordinary=value"),
    ],
)
def test_redacting_filter_preserves_keys_and_hides_values(message: str, expected: str) -> None:
    record = logging.LogRecord("test", logging.INFO, __file__, 1, message, (), None)

    assert RedactingFilter().filter(record) is True
    assert record.getMessage() == expected


def test_redacting_filter_handles_formatted_log_arguments() -> None:
    record = logging.LogRecord(
        "test",
        logging.INFO,
        __file__,
        1,
        "token=%s",
        ("secret-value",),
        None,
    )

    RedactingFilter().filter(record)

    assert record.getMessage() == "token=[REDACTED]"
    assert record.args == ()
