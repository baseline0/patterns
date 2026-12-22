"""Executable evaluation evidence for the four READ tools this repo serves.

The declarative catalog is ``cases.yaml``; this module carries exactly one test per
case id, and the parity tests at the bottom keep the two in lockstep. Every executable
case drives the real MCP tool boundary (``build_server().call_tool``) against a temp
copy of the committed ``site/catalog.json``: the temp root is injected through
``pattern_index.index._root``, so a case proves the tool reads the catalog it was
given and nothing else.

Cases are deterministic and offline. The streamable-HTTP transport is a real service
this suite cannot provide, so those cases are marked blocked in the catalog and
skipped here with the recorded reason, never faked.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from constants import REPO_ROOT
from mcp.types import CallToolResult, TextContent

from pattern_index import index
from pattern_index.mcp_server import build_server

CASES_PATH = Path(__file__).with_name("cases.yaml")
CATALOG_PATH = REPO_ROOT / "site" / "catalog.json"
MANIFEST_PATH = REPO_ROOT / "tool.manifest.json"
OWNED_TOOLS = ("list_families", "list_patterns", "search_patterns", "get_pattern")
EXPECTED_STATUSES = frozenset({"success", "error", "blocked"})
PATTERN_FIELDS = ("id", "title", "family", "kind", "summary", "source", "tags")
SEARCH_FIELDS = ("id", "title", "family", "kind", "summary")


# ============================================================================
# Catalog
# ============================================================================


def _catalog() -> dict[str, Any]:
    document = yaml.safe_load(CASES_PATH.read_text(encoding="utf-8"))
    assert isinstance(document, dict), "cases.yaml must be a mapping"
    return document


def _cases() -> list[dict[str, Any]]:
    cases = _catalog().get("cases")
    assert isinstance(cases, list), "cases.yaml must declare a cases list"
    return cases


def _case(case_id: str) -> dict[str, Any]:
    matches = [case for case in _cases() if case["id"] == case_id]
    assert len(matches) == 1, f"{case_id}: expected exactly one catalog entry, found {len(matches)}"
    return matches[0]


def _blocked_reason(case_id: str) -> str:
    case = _case(case_id)
    assert case["expected_status"] == "blocked", f"{case_id}: expected a blocked case"
    reason = case["expected"].get("reason")
    assert isinstance(reason, str) and reason, f"{case_id}: a blocked case must record its reason"
    return reason


# ============================================================================
# Fixtures and helpers
# ============================================================================


@pytest.fixture
def catalog_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A temp repo root holding a copy of the committed catalog, used instead of the checkout."""
    site = tmp_path / "site"
    site.mkdir()
    (site / "catalog.json").write_bytes(CATALOG_PATH.read_bytes())
    monkeypatch.setattr(index, "_root", lambda: tmp_path)
    return tmp_path


def _committed_catalog() -> dict[str, Any]:
    document = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def _items() -> list[dict[str, Any]]:
    items = _committed_catalog()["items"]
    assert isinstance(items, list)
    return items


def _call(name: str, arguments: dict[str, Any]) -> Any:
    result = asyncio.run(build_server().call_tool(name, arguments))
    assert isinstance(result, CallToolResult), f"{name} did not return a tool result: {result!r}"
    assert result.content, f"{name} returned no content"
    block = result.content[0]
    assert isinstance(block, TextContent), f"{name} returned non-text content: {block!r}"
    return json.loads(block.text)


def _write_catalog(root: Path, items: list[dict[str, Any]]) -> None:
    document = {"schema_version": _committed_catalog().get("schema_version", 1), "items": items}
    (root / "site" / "catalog.json").write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def _prune_catalog(root: Path, keep_ids: set[str]) -> None:
    _write_catalog(root, [item for item in _items() if item["id"] in keep_ids])


def _haystack(item: dict[str, Any]) -> str:
    return " ".join([item["id"], item["title"], item["summary"], " ".join(item.get("tags") or [])]).lower()


def _expected_search(query: str) -> list[dict[str, Any]]:
    text = query.lower().strip()
    if not text:
        return []
    return [item for item in _items() if text in _haystack(item)]


# ============================================================================
# list_families
# ============================================================================


def test_case_list_families_returns_every_catalog_family(catalog_root: Path) -> None:
    result = _call("list_families", {})

    assert result == _committed_catalog()["families"]
    assert len(result) == 12
    assert result[0] == "architecture"
    assert result[-1] == "testing"


def test_case_list_families_matches_the_item_families(catalog_root: Path) -> None:
    result = _call("list_families", {})

    expected = sorted({item["family"] for item in _items() if item.get("family")})
    assert result == expected
    assert result == sorted(set(result))
    assert "" not in result


def test_case_list_families_reads_the_temp_catalog_copy(catalog_root: Path) -> None:
    _prune_catalog(catalog_root, {"observer", "heapify-linear"})

    result = _call("list_families", {})

    assert result == ["design-patterns", "proofs"]


def test_case_list_families_payload_is_a_json_string_array(catalog_root: Path) -> None:
    result = _call("list_families", {})

    assert isinstance(result, list)
    assert all(isinstance(family, str) and family for family in result)
    assert json.loads(json.dumps(result)) == result


def test_case_list_families_is_deterministic(catalog_root: Path) -> None:
    assert _call("list_families", {}) == _call("list_families", {})


def test_case_list_families_ignores_items_with_an_empty_family(catalog_root: Path) -> None:
    extra = {
        "id": "empty-family",
        "title": "Empty family",
        "family": "",
        "kind": "style",
        "summary": "",
        "source": "",
        "tags": [],
    }
    _write_catalog(catalog_root, [*_items(), extra])

    result = _call("list_families", {})

    assert result == _committed_catalog()["families"]
    assert "" not in result


def test_case_list_families_over_streamable_http_is_blocked() -> None:
    pytest.skip(_blocked_reason("list-families-over-streamable-http-is-blocked"))


# ============================================================================
# list_patterns
# ============================================================================


def test_case_list_patterns_unfiltered_returns_the_whole_catalog(catalog_root: Path) -> None:
    result = _call("list_patterns", {})

    assert len(result) == len(_items()) == _committed_catalog()["total"]
    assert [entry["id"] for entry in result] == [item["id"] for item in _items()]
    for entry in result:
        assert set(entry) == set(PATTERN_FIELDS)


def test_case_list_patterns_filters_by_family(catalog_root: Path) -> None:
    result = _call("list_patterns", {"family": "design-patterns"})

    expected = [item for item in _items() if item["family"] == "design-patterns"]
    assert [entry["id"] for entry in result] == [item["id"] for item in expected]
    assert len(result) == 25
    assert {entry["family"] for entry in result} == {"design-patterns"}


def test_case_list_patterns_filters_by_kind(catalog_root: Path) -> None:
    result = _call("list_patterns", {"kind": "proof"})

    expected = [item for item in _items() if item["kind"] == "proof"]
    assert [entry["id"] for entry in result] == [item["id"] for item in expected]
    assert len(result) == 6
    assert {entry["kind"] for entry in result} == {"proof"}


def test_case_list_patterns_combines_family_and_kind(catalog_root: Path) -> None:
    result = _call("list_patterns", {"family": "design-patterns", "kind": "behavioral"})
    impossible = _call("list_patterns", {"family": "design-patterns", "kind": "proof"})

    expected = [item for item in _items() if item["family"] == "design-patterns" and item["kind"] == "behavioral"]
    assert [entry["id"] for entry in result] == [item["id"] for item in expected]
    assert len(result) == 10
    assert {entry["family"] for entry in result} == {"design-patterns"}
    assert {entry["kind"] for entry in result} == {"behavioral"}
    assert impossible == []


def test_case_list_patterns_blank_filters_mean_no_filter(catalog_root: Path) -> None:
    assert _call("list_patterns", {"family": "", "kind": ""}) == _call("list_patterns", {})


def test_case_list_patterns_preserves_catalog_order_and_duplicate_ids(catalog_root: Path) -> None:
    result = _call("list_patterns", {})

    assert [entry["id"] for entry in result] == [item["id"] for item in _items()]
    event_driven = [entry for entry in result if entry["id"] == "event-driven"]
    assert len(event_driven) == 2
    assert [entry["family"] for entry in event_driven] == ["architecture", "providers"]


def test_case_list_patterns_over_streamable_http_is_blocked() -> None:
    pytest.skip(_blocked_reason("list-patterns-over-streamable-http-is-blocked"))


# ============================================================================
# search_patterns
# ============================================================================


def test_case_search_patterns_finds_observer(catalog_root: Path) -> None:
    result = _call("search_patterns", {"query": "observer"})

    assert [entry["id"] for entry in result] == ["observer"]
    assert set(result[0]) == set(SEARCH_FIELDS)
    assert result[0]["family"] == "design-patterns"
    assert result[0]["kind"] == "behavioral"


def test_case_search_patterns_is_case_insensitive(catalog_root: Path) -> None:
    lower = _call("search_patterns", {"query": "observer"})

    assert _call("search_patterns", {"query": "OBSERVER"}) == lower
    assert _call("search_patterns", {"query": "Observer"}) == lower


def test_case_search_patterns_matches_any_indexed_field(catalog_root: Path) -> None:
    result = _call("search_patterns", {"query": "proof"})

    expected = _expected_search("proof")
    assert [entry["id"] for entry in result] == [item["id"] for item in expected]
    assert {"lean4-tactics", "visual-hub"} <= {entry["id"] for entry in result}
    assert any(entry["kind"] != "proof" for entry in result)


def test_case_search_patterns_blank_query_returns_nothing(catalog_root: Path) -> None:
    assert _call("search_patterns", {"query": "   "}) == []
    assert _call("search_patterns", {"query": ""}) == []


def test_case_search_patterns_no_match_returns_an_empty_list(catalog_root: Path) -> None:
    result = _call("search_patterns", {"query": "zzz-no-match"})

    assert result == []


def test_case_search_patterns_reads_the_temp_catalog_copy(catalog_root: Path) -> None:
    _prune_catalog(catalog_root, {"observer"})

    assert _call("search_patterns", {"query": "proof"}) == []
    assert [entry["id"] for entry in _call("search_patterns", {"query": "observer"})] == ["observer"]


def test_case_search_patterns_over_streamable_http_is_blocked() -> None:
    pytest.skip(_blocked_reason("search-patterns-over-streamable-http-is-blocked"))


# ============================================================================
# get_pattern
# ============================================================================


def test_case_get_pattern_returns_known_metadata(catalog_root: Path) -> None:
    result = _call("get_pattern", {"pattern_id": "observer"})

    assert result["ok"] is True
    assert result["id"] == "observer"
    assert result["title"] == "Observer"
    assert result["family"] == "design-patterns"
    assert result["kind"] == "behavioral"
    assert result["summary"]


def test_case_get_pattern_unknown_id_is_a_structured_miss(catalog_root: Path) -> None:
    result = _call("get_pattern", {"pattern_id": "no-such-pattern-xyz"})

    assert result == {"ok": False, "error": "unknown pattern: no-such-pattern-xyz"}


def test_case_get_pattern_duplicate_id_returns_the_first_catalog_item(catalog_root: Path) -> None:
    first = next(item for item in _items() if item["id"] == "event-driven")

    result = _call("get_pattern", {"pattern_id": "event-driven"})

    assert result["ok"] is True
    assert result["family"] == first["family"] == "architecture"
    assert result["title"] == first["title"] == "Event-Driven Architecture"


def test_case_get_pattern_agrees_with_list_patterns_for_every_id(catalog_root: Path) -> None:
    listed: dict[str, dict[str, Any]] = {}
    for entry in _call("list_patterns", {}):
        listed.setdefault(entry["id"], entry)

    assert len(listed) == 92
    checked = ("id", "title", "family", "kind", "summary")
    for pattern_id, entry in listed.items():
        got = _call("get_pattern", {"pattern_id": pattern_id})
        assert got["ok"] is True, pattern_id
        assert {key: got[key] for key in checked} == {key: entry[key] for key in checked}, pattern_id


def test_case_get_pattern_ids_are_exact_not_prefixes(catalog_root: Path) -> None:
    assert _call("get_pattern", {"pattern_id": "observ"})["ok"] is False
    assert _call("get_pattern", {"pattern_id": "Observer"})["ok"] is False
    assert _call("get_pattern", {"pattern_id": ""})["ok"] is False


def test_case_get_pattern_reads_the_temp_catalog_copy(catalog_root: Path) -> None:
    all_ids = {item["id"] for item in _items()}
    _prune_catalog(catalog_root, all_ids - {"observer"})

    assert _call("get_pattern", {"pattern_id": "observer"})["ok"] is False
    assert _call("get_pattern", {"pattern_id": "architecture-catalogue"})["ok"] is True


def test_case_get_pattern_over_streamable_http_is_blocked() -> None:
    pytest.skip(_blocked_reason("get-pattern-over-streamable-http-is-blocked"))


# ============================================================================
# Catalog invariants: the declaration and the executable cases stay in lockstep
# ============================================================================


def _implemented_case_ids() -> set[str]:
    prefix = "test_case_"
    return {name[len(prefix) :] for name, value in globals().items() if name.startswith(prefix) and callable(value)}


def test_every_catalog_case_has_exactly_one_implementation() -> None:
    declared = {case["id"].replace("-", "_") for case in _cases()}
    implemented = _implemented_case_ids()

    assert declared == implemented, (
        f"declared without a test: {sorted(declared - implemented)}; "
        f"test without a declared case: {sorted(implemented - declared)}"
    )


def test_catalog_case_ids_are_unique_and_cover_the_owned_tools() -> None:
    ids = [case["id"] for case in _cases()]
    assert len(ids) == len(set(ids))
    assert {case["tool"] for case in _cases()} == set(OWNED_TOOLS)


def test_every_owned_tool_declares_at_least_five_executable_cases() -> None:
    counts = dict.fromkeys(OWNED_TOOLS, 0)
    for case in _cases():
        if case["expected_status"] != "blocked":
            counts[case["tool"]] += 1
    assert all(count >= 5 for count in counts.values()), counts


def test_every_case_carries_the_central_evidence_fields() -> None:
    for case in _cases():
        assert case["tool"] in OWNED_TOOLS, case["id"]
        assert isinstance(case["description"], str) and case["description"].strip(), case["id"]
        assert isinstance(case["input"], dict), case["id"]
        assert isinstance(case["expected"], dict) and case["expected"], case["id"]
        assert case["expected_status"] in EXPECTED_STATUSES, case["id"]
        assert isinstance(case["rationale"], str) and case["rationale"].strip(), case["id"]


def test_blocked_cases_record_a_reason_instead_of_a_result() -> None:
    blocked = [case for case in _cases() if case["expected_status"] == "blocked"]
    assert blocked, "the HTTP transport is a real dependency, so at least one case is blocked"
    for case in blocked:
        reason = case["expected"].get("reason")
        assert isinstance(reason, str) and reason.strip(), case["id"]


def test_manifest_declares_this_suite_and_evidence_with_repo_relative_posix_paths() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    declared = [manifest["eval_cases"], *manifest["evidence"]]
    assert manifest["eval_cases"] == "tests/evaluation/cases.yaml"
    assert "tests/evaluation/test_cases.py" in manifest["evidence"]
    assert set(manifest["capabilities"]) == set(OWNED_TOOLS)
    for path in declared:
        assert not path.startswith("/"), path
        assert "\\" not in path, path
        assert (REPO_ROOT / path).is_file(), path
