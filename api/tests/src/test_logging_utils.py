import json
import logging
import sys

import pytest

from src.logging_utils import JsonFormatter, configure_logging


def _format(record: logging.LogRecord) -> dict:
    return json.loads(JsonFormatter().format(record))


def test_json_formatter_includes_standard_fields():
    record = logging.LogRecord(
        name="app.access",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="api_call",
        args=(),
        exc_info=None,
    )

    payload = _format(record)

    assert payload["level"] == "INFO"
    assert payload["logger"] == "app.access"
    assert payload["message"] == "api_call"
    assert "timestamp" in payload


def test_json_formatter_merges_extra_fields():
    logger = logging.getLogger("test_json_formatter_merges_extra_fields")
    record = logger.makeRecord(
        logger.name,
        logging.INFO,
        __file__,
        1,
        "api_call",
        (),
        None,
        extra={"request_id": "req-1", "duration_ms": 12.3, "usage": {"total_tokens": 5}},
    )

    payload = _format(record)

    assert payload["request_id"] == "req-1"
    assert payload["duration_ms"] == pytest.approx(12.3)
    assert payload["usage"] == {"total_tokens": 5}


def test_configure_logging_accepts_lowercase_level():
    root = logging.getLogger()
    original_level, original_handlers = root.level, root.handlers
    try:
        configure_logging("warning")
        assert root.level == logging.WARNING
    finally:
        root.setLevel(original_level)
        root.handlers = original_handlers


def test_configure_logging_falls_back_to_info_on_invalid_level(capsys):
    # configure_logging replaces root.handlers wholesale, so capture what it
    # actually writes (stdout) rather than relying on caplog's own handler.
    root = logging.getLogger()
    original_level, original_handlers = root.level, root.handlers
    try:
        configure_logging("not-a-level")
        assert root.level == logging.INFO
    finally:
        root.setLevel(original_level)
        root.handlers = original_handlers

    out = capsys.readouterr().out
    payload = json.loads(out.strip().splitlines()[-1])
    assert payload["level"] == "WARNING"
    assert "not-a-level" in payload["message"]


def test_json_formatter_includes_exception_info():
    logger = logging.getLogger("test_json_formatter_includes_exception_info")
    try:
        raise ValueError("boom")
    except ValueError:
        record = logger.makeRecord(
            logger.name,
            logging.ERROR,
            __file__,
            1,
            "failed",
            (),
            sys.exc_info(),
        )

    payload = _format(record)

    assert "boom" in payload["exc_info"]


def test_trace_middleware_propagates_incoming_id_and_generates_otherwise():
    from fastapi import FastAPI
    from starlette.testclient import TestClient

    from src.logging_utils import TraceMiddleware, trace_id_var

    app = FastAPI()
    app.add_middleware(TraceMiddleware)

    @app.get("/")
    def root():
        return {"trace_id": trace_id_var.get()}

    client = TestClient(app)

    with_header = client.get("/", headers={"X-Request-ID": "abc"})
    assert with_header.headers["x-request-id"] == "abc"
    assert with_header.json() == {"trace_id": "abc"}

    generated = client.get("/")
    assert generated.headers["x-request-id"] == generated.json()["trace_id"]
    assert len(generated.json()["trace_id"]) == 32
