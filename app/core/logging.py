import logging
import re

_SECRET_PATTERN = re.compile(
    r"""(?i)\b(token|secret|password|api[_-]?key)\b(\s*[=:]\s*)("[^"]*"|'[^']*'|[^\s&,;]+)"""
)


class RedactingFilter(logging.Filter):
    """Redact common secret assignments before a record reaches a handler."""

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        message = _SECRET_PATTERN.sub(
            lambda match: f"{match.group(1)}{match.group(2)}[REDACTED]",
            message,
        )
        record.msg = message
        record.args = ()
        return True


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)
