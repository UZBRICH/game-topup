import logging
import re
_PATTERNS=[re.compile(r'(?i)(token|secret|password|api[_-]?key)=([^&\\s]+)')]
class RedactingFilter(logging.Filter):
    def filter(self,record:logging.LogRecord)->bool:
        message=record.getMessage()
        for pattern in _PATTERNS: message=pattern.sub(r'\\1=[REDACTED]',message)
        record.msg=message; record.args=(); return True
def configure_logging()->None:
    handler=logging.StreamHandler(); handler.addFilter(RedactingFilter())
    logging.basicConfig(level=logging.INFO,handlers=[handler],force=True)
