"""JSON-lines logging to stdout, with a per-request trace_id.

The trace_id comes from the X-Request-ID header (or is generated), and is echoed in the
response headers. Use `trace_headers()` to propagate it to outgoing service calls.
"""

import json
import logging
import sys
import uuid
from contextvars import ContextVar

TRACE_HEADER = "X-Request-ID"

trace_id_var: ContextVar[str | None] = ContextVar("trace_id", default=None)


def new_trace_id() -> str:
    """Generate a new random trace id."""
    return uuid.uuid4().hex


class TraceMiddleware:
    """Pure ASGI middleware that sets the trace id and echoes it in the response headers.

    Not BaseHTTPMiddleware: that breaks client-disconnect handling of SSE streams.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        """Handle an ASGI call, tracing HTTP requests."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        incoming = dict(scope["headers"]).get(TRACE_HEADER.lower().encode())
        trace_id = incoming.decode("latin-1") if incoming else new_trace_id()
        trace_id_var.set(trace_id)

        async def send_with_trace(message):
            if message["type"] == "http.response.start":
                message.setdefault("headers", [])
                trace_header = (TRACE_HEADER.lower().encode(), trace_id.encode("latin-1"))
                message["headers"] = [*message["headers"], trace_header]
            await send(message)

        await self.app(scope, receive, send_with_trace)


def trace_headers() -> dict[str, str]:
    """Headers that propagate the trace id to outgoing service calls."""
    trace_id = trace_id_var.get()
    return {TRACE_HEADER: trace_id} if trace_id else {}


_STANDARD_LOG_RECORD_FIELDS = set(logging.makeLogRecord({}).__dict__)


class JsonFormatter(logging.Formatter):
    """Format log records as one JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        """Render a log record as JSON."""
        payload = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        trace_id = trace_id_var.get()
        if trace_id:
            payload["trace_id"] = trace_id
        for key, value in record.__dict__.items():
            if key not in _STANDARD_LOG_RECORD_FIELDS:
                payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Send all logs to stdout as JSON lines, at the given level."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]

    # Route uvicorn/gunicorn loggers through the same JSON handler.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "gunicorn.error"):
        lg = logging.getLogger(name)
        lg.handlers.clear()
        lg.propagate = True
    # Disable uvicorn access lines: they are noisy, add your own access logging if needed.
    logging.getLogger("uvicorn.access").disabled = True
    # httpx logs every request at INFO.
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)

    normalized = (level or "INFO").strip().upper()
    if normalized not in logging._nameToLevel:
        root.setLevel("INFO")
        root.warning("Ignoring invalid LOG_LEVEL %r, falling back to INFO", level)
    else:
        root.setLevel(normalized)
