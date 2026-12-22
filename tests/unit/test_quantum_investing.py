"""Regression tests for the quantum-investing case study modules.

The case study keeps its own runnable project (``data-engineering/case_studies/quantum_investing``),
so the modules are loaded by path here and exercised hermetically: an in-memory SQLite database for
the API and a stub toolbox package for the ETF script. No network, no files written.
"""

from __future__ import annotations

import ast
import asyncio
import importlib.util
import inspect
import sqlite3
import sys
import uuid
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any, cast

import pytest
from constants import REPO_ROOT
from fastapi import HTTPException

QUANTUM_INVESTING = REPO_ROOT / "data-engineering" / "case_studies" / "quantum_investing"


def _load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --- api/serve.py -----------------------------------------------------------------------------------------------------


@pytest.fixture
def serve(monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[ModuleType, sqlite3.Connection]]:
    """Load serve.py against a shared in-memory database; the keeper keeps the data alive."""
    module = _load_module("quantum_serve", QUANTUM_INVESTING / "api" / "serve.py")
    uri = f"file:quantum_metrics_{uuid.uuid4().hex}?mode=memory&cache=shared"
    keeper = sqlite3.connect(uri, uri=True)
    keeper.execute(
        "CREATE TABLE raw_weather (id INTEGER PRIMARY KEY, date TEXT, station_id TEXT, raw_data TEXT, fetched_at TEXT)"
    )
    keeper.executemany(
        "INSERT INTO raw_weather (date, station_id, raw_data, fetched_at) VALUES (?, ?, ?, ?)",
        [
            ("2024-01-01", "brandon", '{"temp_max_c": 10, "temp_min_c": 1, "precipitation_mm": 2}', "2024-01-02"),
            (
                "2024-01-02",
                "winnipeg_pearson",
                '{"temp_max_c": 5, "temp_min_c": -2, "precipitation_mm": 0}',
                "2024-01-03",
            ),
            ("2024-01-03", "brandon", '{"temp_max_c": 8, "temp_min_c": 0, "precipitation_mm": 1}', "2024-01-04"),
        ],
    )
    keeper.commit()

    real_connect = sqlite3.connect

    def connect(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        connection = real_connect(uri, uri=True)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(module.sqlite3, "connect", connect)
    try:
        yield module, keeper
    finally:
        keeper.close()


def test_observations_binds_the_station_filter_as_data(serve: tuple[ModuleType, sqlite3.Connection]) -> None:
    module, keeper = serve
    hostile = "brandon' OR 1=1 --"

    rows = asyncio.run(module.get_observations(station_id=hostile, limit=10, order="desc"))

    assert rows == []
    assert keeper.execute("SELECT COUNT(*) FROM raw_weather").fetchone()[0] == 3


def test_observations_rejects_a_sort_order_outside_the_whitelist(
    serve: tuple[ModuleType, sqlite3.Connection],
) -> None:
    module, keeper = serve
    injected = cast(Any, "date; DROP TABLE raw_weather")

    with pytest.raises(HTTPException) as excinfo:
        asyncio.run(module.get_observations(station_id=None, limit=10, order=injected))

    assert excinfo.value.status_code == 422
    assert keeper.execute("SELECT COUNT(*) FROM raw_weather").fetchone()[0] == 3


def test_observations_orders_only_by_the_whitelisted_direction(
    serve: tuple[ModuleType, sqlite3.Connection],
) -> None:
    module, _ = serve

    ascending = asyncio.run(module.get_observations(station_id=None, limit=10, order="asc"))
    descending = asyncio.run(module.get_observations(station_id=None, limit=10, order="desc"))

    assert [row["date"] for row in ascending] == ["2024-01-01", "2024-01-02", "2024-01-03"]
    assert [row["date"] for row in descending] == ["2024-01-03", "2024-01-02", "2024-01-01"]


def test_monthly_metrics_binds_the_station_filter_as_data(serve: tuple[ModuleType, sqlite3.Connection]) -> None:
    module, keeper = serve
    hostile = "brandon' OR 1=1 --"

    rows = asyncio.run(module.get_monthly_metrics(station_id=hostile, year=None))

    assert rows == []
    assert keeper.execute("SELECT COUNT(*) FROM raw_weather").fetchone()[0] == 3


# --- scripts/fetch_etfs.py -------------------------------------------------------------------------------------------


@dataclass
class _FakeResult:
    success: bool
    data: list[dict[str, Any]]
    metadata: dict[str, Any]
    error: str | None = None


@dataclass
class _FakeToolbox:
    queries: list[dict[str, Any]] = field(default_factory=list)

    async def execute(self, query: dict[str, Any]) -> _FakeResult:
        self.queries.append(query)
        return _FakeResult(
            success=True,
            data=[
                {
                    "ticker": "QTUM",
                    "name": "Quantum ETF",
                    "focus": "quantum_specific",
                    "price_usd": 1.5,
                    "aum_millions": 2.0,
                    "data_source": "fake",
                }
            ],
            metadata={"count": 1, "yfinance_available": False},
        )


@pytest.fixture
def fetch_etfs(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Load fetch_etfs.py with a stub toolbox package, since the real one is a sibling project."""
    scrapers = ModuleType("toolboxes.scrapers")

    class ETFFinderToolbox:
        async def execute(self, query: dict[str, Any]) -> _FakeResult:
            raise AssertionError("the module-level class must not be constructed by main")

    setattr(scrapers, "ETFFinderToolbox", ETFFinderToolbox)
    toolboxes = ModuleType("toolboxes")
    setattr(toolboxes, "scrapers", scrapers)
    monkeypatch.setitem(sys.modules, "toolboxes", toolboxes)
    monkeypatch.setitem(sys.modules, "toolboxes.scrapers", scrapers)
    return _load_module("fetch_etfs", QUANTUM_INVESTING / "scripts" / "fetch_etfs.py")


def test_fetch_etfs_does_not_mutate_sys_path() -> None:
    source = (QUANTUM_INVESTING / "scripts" / "fetch_etfs.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    sys_path_uses = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and node.attr == "path"
        and isinstance(node.value, ast.Name)
        and node.value.id == "sys"
    ]

    assert sys_path_uses == []


def test_fetch_etfs_main_requires_a_toolbox(fetch_etfs: ModuleType) -> None:
    parameter = inspect.signature(fetch_etfs.main).parameters["toolbox"]

    assert parameter.default is inspect.Parameter.empty


def test_fetch_etfs_main_uses_the_injected_toolbox(fetch_etfs: ModuleType) -> None:
    toolbox = _FakeToolbox()

    asyncio.run(fetch_etfs.main(toolbox))

    assert toolbox.queries == [{"theme": "quantum computing", "focus": "quantum_specific", "min_aum": 0}]
