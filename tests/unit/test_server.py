"""Boundary tests for the patterns HTTP server: bearer auth policy and readiness probing.

The middleware is a thin shell over two pure helpers (`_auth_required`, `_is_authorized`),
so the policy is pinned here without needing an HTTP client or a live MCP session.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from pattern_index.server import PROBE_PATHS, _auth_required, _check_ready, _is_authorized


def test_is_authorized_accepts_the_exact_bearer_token():
    assert _is_authorized("Bearer s3cret", "s3cret") is True


def test_is_authorized_accepts_scheme_case_insensitively():
    # RFC 7235 section 2.1: the auth-scheme name is case-insensitive.
    assert _is_authorized("bearer s3cret", "s3cret") is True
    assert _is_authorized("BEARER s3cret", "s3cret") is True


def test_is_authorized_tolerates_surrounding_whitespace():
    assert _is_authorized("Bearer   s3cret  ", "s3cret") is True


def test_is_authorized_rejects_missing_malformed_or_wrong_credentials():
    assert _is_authorized(None, "s3cret") is False
    assert _is_authorized("", "s3cret") is False
    assert _is_authorized("Bearer", "s3cret") is False
    assert _is_authorized("Bearer ", "s3cret") is False
    assert _is_authorized("Basic s3cret", "s3cret") is False
    assert _is_authorized("Bearer wrong", "s3cret") is False


def test_auth_required_covers_probe_bypass_and_local_dev_posture():
    for path in PROBE_PATHS:
        assert _auth_required(path, "s3cret") is False
    assert _auth_required("/mcp", "s3cret") is True
    # No key configured: authorization stays disabled (local-development posture).
    assert _auth_required("/mcp", None) is False
    assert _auth_required("/mcp", "") is False


def test_check_ready_creates_the_directory_and_cleans_up_its_probe(tmp_path: Path):
    data_dir = tmp_path / "nested" / "data"

    payload = _check_ready(data_dir)

    assert payload == {"status": "ready", "data_dir": str(data_dir)}
    assert data_dir.is_dir()
    assert not (data_dir / ".readyz-probe").exists()


def test_check_ready_reports_failure_and_logs_it(tmp_path: Path, caplog: pytest.LogCaptureFixture):
    blocked = tmp_path / "data"
    blocked.write_text("a file, not a directory", encoding="utf-8")

    with caplog.at_level(logging.WARNING):
        payload = _check_ready(blocked)

    assert payload["status"] == "not_ready"
    assert payload["data_dir"] == str(blocked)
    assert "error" in payload
    # The failure must not be swallowed: the traceback context is logged at the boundary.
    assert "readiness probe failed" in caplog.text
