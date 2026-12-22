"""Executable contract tests for the patterns MCP tool boundary.

`src/pattern_index/contracts.py` is the code-as-docs home of the gateway policy:
these tests are the enforcement named by its Specification Map.
"""

from __future__ import annotations

from typing import cast

import pytest

from pattern_index.contracts import (
    AUTH_REQUIREMENT,
    BOUNDARY,
    READ_TOOLS,
    TOOL_CONTRACTS,
    WRITE_TOOLS,
    AuthRequirement,
    ToolBoundary,
    ToolContract,
    ToolEffect,
    effect_for,
    requires_approval,
)


def test_tool_contracts_are_unique_and_name_sorted():
    names = [contract.name for contract in TOOL_CONTRACTS]
    assert names == sorted(names)
    assert len(set(names)) == len(names)


def test_boundary_is_the_declared_server_surface():
    assert BOUNDARY.server_name == "patterns"
    assert BOUNDARY.auth is AUTH_REQUIREMENT is AuthRequirement.TOOL_CORE_AUTH_HTTP
    assert BOUNDARY.contracts == TOOL_CONTRACTS


def test_every_declared_tool_is_read_only_and_no_write_tool_is_exposed():
    assert [contract.effect for contract in TOOL_CONTRACTS] == [ToolEffect.READ] * len(TOOL_CONTRACTS)
    assert frozenset(contract.name for contract in TOOL_CONTRACTS) == READ_TOOLS
    assert frozenset() == WRITE_TOOLS


def test_unknown_tools_are_denied_fail_closed():
    with pytest.raises(KeyError, match="unknown tool"):
        effect_for("not-a-tool")
    assert requires_approval("not-a-tool") is True


def test_known_read_tools_resolve_and_need_no_approval():
    for name in READ_TOOLS:
        assert effect_for(name) is ToolEffect.READ
        assert requires_approval(name) is False


@pytest.mark.parametrize("name", ["", " padded ", "has space"])
def test_tool_contract_rejects_invalid_names(name: str):
    with pytest.raises(ValueError):
        ToolContract(name=name, effect=ToolEffect.READ)


def test_tool_contract_rejects_a_non_tool_effect():
    with pytest.raises(TypeError):
        ToolContract(name="tool", effect=cast(ToolEffect, "read"))


def test_tool_contract_rejects_a_network_read():
    with pytest.raises(ValueError, match="network calls are writes"):
        ToolContract(name="fetch", effect=ToolEffect.READ, network=True)


def test_boundary_rejects_an_empty_surface():
    with pytest.raises(ValueError, match="at least one"):
        ToolBoundary(server_name="s", auth=AUTH_REQUIREMENT, contracts=())


def test_boundary_rejects_duplicate_and_unsorted_contracts():
    a = ToolContract(name="a", effect=ToolEffect.READ)
    b = ToolContract(name="b", effect=ToolEffect.READ)
    with pytest.raises(ValueError, match="duplicate"):
        ToolBoundary(server_name="s", auth=AUTH_REQUIREMENT, contracts=(a, a))
    with pytest.raises(ValueError, match="name-sorted"):
        ToolBoundary(server_name="s", auth=AUTH_REQUIREMENT, contracts=(b, a))


def test_boundary_rejects_invalid_server_name_and_auth():
    contract = ToolContract(name="a", effect=ToolEffect.READ)
    with pytest.raises(ValueError, match="server name"):
        ToolBoundary(server_name="", auth=AUTH_REQUIREMENT, contracts=(contract,))
    with pytest.raises(TypeError, match="auth requirement"):
        ToolBoundary(server_name="s", auth=cast(AuthRequirement, "http"), contracts=(contract,))


def test_boundary_rejects_entries_that_are_not_tool_contracts():
    with pytest.raises(TypeError, match="ToolContract"):
        ToolBoundary(
            server_name="s",
            auth=AUTH_REQUIREMENT,
            contracts=cast(tuple[ToolContract, ...], ("list_families",)),
        )
