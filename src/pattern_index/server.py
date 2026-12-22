"""HTTP server for patterns: /healthz, /readyz, /mcp.

## Specification Map

| Rule or Invariant | Authority | Enforcement |
|---|---|---|
| Probe paths stay unauthenticated; every other path needs the fleet bearer credential once `FLEET_API_KEY` is set (unset means auth is off, the local-development posture) | tool-core `src/tool_core/auth.py` Specification Map; `contracts.AUTH_REQUIREMENT` | `_auth_required` + `tests/unit/test_server.py::test_auth_required_covers_probe_bypass_and_local_dev_posture` |
| Bearer comparison is constant-time and the scheme name is case-insensitive | RFC 7235 section 2.1, RFC 6750 section 2.1; tool-core auth policy | `_is_authorized` + `tests/unit/test_server.py::test_is_authorized_accepts_scheme_case_insensitively` |
| A readiness failure yields `not_ready` (HTTP 503) and is logged, never raised out of the probe | `/readyz` readiness contract in this module | `_check_ready` + `tests/unit/test_server.py::test_check_ready_reports_failure_and_logs_it` |
"""

from __future__ import annotations

import hmac
import logging
import os
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from .mcp_server import build_server

logger = logging.getLogger(__name__)

PROBE_PATHS = frozenset({"/health", "/healthz", "/ready", "/readyz"})


def _auth_required(path: str, fleet_key: str | None) -> bool:
    """True when a path needs the bearer credential: a non-probe path with a configured key."""
    return path not in PROBE_PATHS and bool(fleet_key)


def _is_authorized(authorization: str | None, fleet_key: str) -> bool:
    """Constant-time check of a ``Bearer`` credential; the scheme name is case-insensitive (RFC 7235)."""
    scheme, _, credential = (authorization or "").partition(" ")
    token = credential.strip()
    return scheme.lower() == "bearer" and bool(token) and hmac.compare_digest(token.encode(), fleet_key.encode())


def _check_ready(data_dir: Path) -> dict[str, object]:
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        probe = data_dir / ".readyz-probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return {"status": "ready", "data_dir": str(data_dir)}
    except Exception as exc:
        logger.warning("readiness probe failed for %s", data_dir, exc_info=exc)
        return {"status": "not_ready", "data_dir": str(data_dir), "error": str(exc)}


def _build_http_app(mcp_instance: Any) -> FastAPI:
    data_dir = Path(os.environ.get("FLEET_DATA_DIR", "/data"))
    streamable_app = mcp_instance.streamable_http_app(streamable_http_path="/mcp", json_response=True)
    lifespan = getattr(streamable_app.router, "lifespan_context", None)
    app = FastAPI(title="patterns", version="0.1.0", lifespan=lifespan)

    @app.middleware("http")
    async def auth_middleware(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        path = request.url.path.rstrip("/") or "/"
        fleet_key = os.environ.get("FLEET_API_KEY") or ""
        if _auth_required(path, fleet_key) and not _is_authorized(request.headers.get("authorization"), fleet_key):
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
        return await call_next(request)

    @app.get("/health")
    @app.get("/healthz")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    @app.get("/readyz")
    def ready(response: Response) -> dict[str, object]:
        payload = _check_ready(data_dir)
        if payload["status"] != "ready":
            response.status_code = 503
        return payload

    app.mount("/", streamable_app)
    return app


def run(host: str = "0.0.0.0", port: int = 8080) -> None:
    uvicorn.run(_build_http_app(build_server()), host=host, port=port, log_level="info")
