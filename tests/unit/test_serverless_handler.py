"""Regression tests for the serverless API lambda handler.

The handler is a standalone module in a scenario folder, so it is loaded by path. Everything is
pure: events in, API Gateway envelopes out, with no AWS services involved.
"""

from __future__ import annotations

import importlib.util
import json
import logging
from types import ModuleType

import pytest
from constants import REPO_ROOT

HANDLER_PATH = REPO_ROOT / "scenarios" / "02-serverless-api" / "lambda" / "handler.py"


def _load_handler() -> ModuleType:
    spec = importlib.util.spec_from_file_location("serverless_handler", HANDLER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def handler() -> ModuleType:
    return _load_handler()


def test_path_parameter_is_url_decoded(handler: ModuleType) -> None:
    response = handler.handle_hello_with_name("Ada%20Lovelace")

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["message"] == "Hello, Ada Lovelace!"


def test_decode_failure_is_logged_with_its_traceback(
    handler: ModuleType, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def broken_unquote(value: str) -> str:
        raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")

    monkeypatch.setattr(handler, "unquote", broken_unquote)

    with caplog.at_level(logging.WARNING):
        response = handler.handle_hello_with_name("raw-name")

    # The raw name is still served ...
    assert response["statusCode"] == 200
    assert json.loads(response["body"])["parameters"]["name"] == "raw-name"
    # ... and the failure is not swallowed: the record carries the traceback.
    records = [record for record in caplog.records if record.name == handler.__name__]
    assert records
    assert "could not URL-decode" in records[-1].getMessage()
    assert records[-1].exc_info is not None


def test_unknown_route_returns_the_404_envelope(handler: ModuleType) -> None:
    event = {"rawPath": "/missing", "requestContext": {"http": {"method": "GET"}}}

    response = handler.lambda_handler(event, None)

    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["error"] is True
    assert body["status_name"] == "Not Found"


def test_unexpected_failure_returns_the_500_envelope(handler: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    def explode(event: dict[str, object]) -> dict[str, object]:
        raise RuntimeError("boom")

    monkeypatch.setattr(handler, "handle_hello", explode)
    event = {"rawPath": "/hello", "requestContext": {"http": {"method": "GET"}}}

    response = handler.lambda_handler(event, None)

    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["error"] is True
    assert body["status_name"] == "Internal Server Error"
