"""Executable MCP tool-boundary contract for patterns (code-as-docs).

## Specification Map

| Rule or Invariant | Authority | Enforcement |
|---|---|---|
| Gateway-exposed tool set is exactly `TOOL_CONTRACTS` (unique, name-sorted) | fleet-coordination `governance/mcp-registry.yaml`, server `patterns` (policy `patterns_tools`) | `BOUNDARY` `__post_init__` + `tests/unit/test_contracts.py::test_tool_contracts_are_unique_and_name_sorted` |
| Every boundary entry is a `ToolContract` instance | `ToolBoundary` invariant in this module | `ToolBoundary.__post_init__` + `tests/unit/test_contracts.py::test_boundary_rejects_entries_that_are_not_tool_contracts` |
| Each tool's effect (READ) matches the gateway policy factory | fleet-toolbox `src/fleet_toolbox/mcp_gateway/policy.py`, `patterns_tools` | `ToolEffect` per contract + exact-effect test |
| Unknown tools are denied fail-closed (lookup raises; approval check returns True) | fleet-toolbox gateway fail-closed posture | `effect_for` / `requires_approval` + invalid-state tests |
| WRITE tools (none) require a write grant and approval | `patterns_tools` docstring in fleet-toolbox policy.py | `WRITE_TOOLS` empty set + partition tests |
| HTTP transport authorization follows the shared fleet auth rules | tool-core `src/tool_core/auth.py` Specification Map | `AUTH_REQUIREMENT` below + auth test |
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ToolEffect(StrEnum):
    """Whether calling a tool may change state (gateway approval semantics)."""

    READ = "read"
    WRITE = "write"


class AuthRequirement(StrEnum):
    """Transport authorization posture for this server."""

    LOCAL_STDIO_ONLY = "local-stdio-only"
    TOOL_CORE_AUTH_HTTP = "tool-core-auth-http"


AUTH_REQUIREMENT = AuthRequirement.TOOL_CORE_AUTH_HTTP


@dataclass(frozen=True)
class ToolContract:
    """One gateway-exposed MCP tool and its effect."""

    name: str
    effect: ToolEffect
    network: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name or self.name != self.name.strip():
            raise ValueError(f"tool name must be a non-empty stripped string: {self.name!r}")
        if any(ch.isspace() for ch in self.name):
            raise ValueError(f"tool name must not contain whitespace: {self.name!r}")
        if not isinstance(self.effect, ToolEffect):
            raise TypeError(f"tool effect must be a ToolEffect: {self.effect!r}")
        if not isinstance(self.network, bool):
            raise TypeError(f"network flag must be bool: {self.network!r}")
        if self.network and self.effect is not ToolEffect.WRITE:
            raise ValueError(f"network calls are writes by definition: {self.name!r}")


@dataclass(frozen=True)
class ToolBoundary:
    """The full gateway-exposed surface of one MCP server."""

    server_name: str
    auth: AuthRequirement
    contracts: tuple[ToolContract, ...]

    def __post_init__(self) -> None:
        if (
            not isinstance(self.server_name, str)
            or not self.server_name
            or self.server_name != self.server_name.strip()
        ):
            raise ValueError(f"server name must be a non-empty stripped string: {self.server_name!r}")
        if not isinstance(self.auth, AuthRequirement):
            raise TypeError(f"auth requirement must be an AuthRequirement: {self.auth!r}")
        if not self.contracts:
            raise ValueError("an MCP boundary must expose at least one tool contract")
        if not all(isinstance(contract, ToolContract) for contract in self.contracts):
            raise TypeError(f"every boundary entry must be a ToolContract: {self.contracts!r}")
        names = [c.name for c in self.contracts]
        if len(set(names)) != len(names):
            raise ValueError(f"duplicate tool contracts: {names}")
        if names != sorted(names):
            raise ValueError(f"tool contracts must be name-sorted: {names}")


TOOL_CONTRACTS: tuple[ToolContract, ...] = (
    ToolContract(name="get_pattern", effect=ToolEffect.READ),
    ToolContract(name="list_families", effect=ToolEffect.READ),
    ToolContract(name="list_patterns", effect=ToolEffect.READ),
    ToolContract(name="search_patterns", effect=ToolEffect.READ),
)

BOUNDARY = ToolBoundary(server_name="patterns", auth=AUTH_REQUIREMENT, contracts=TOOL_CONTRACTS)

READ_TOOLS: frozenset[str] = frozenset(c.name for c in TOOL_CONTRACTS if c.effect is ToolEffect.READ)
WRITE_TOOLS: frozenset[str] = frozenset(c.name for c in TOOL_CONTRACTS if c.effect is ToolEffect.WRITE)
NETWORK_WRITE_TOOLS: frozenset[str] = frozenset(c.name for c in TOOL_CONTRACTS if c.network)

_BY_NAME: dict[str, ToolContract] = {c.name: c for c in TOOL_CONTRACTS}


def effect_for(name: str) -> ToolEffect:
    """Effect of a gateway-exposed tool; unknown tools are denied (KeyError)."""
    try:
        return _BY_NAME[name].effect
    except KeyError:
        raise KeyError(f"unknown tool for {BOUNDARY.server_name}: {name!r}") from None


def requires_approval(name: str) -> bool:
    """True for WRITE tools and, fail-closed, for unknown tools."""
    contract = _BY_NAME.get(name)
    return contract is None or contract.effect is ToolEffect.WRITE


__all__ = [
    "AUTH_REQUIREMENT",
    "BOUNDARY",
    "NETWORK_WRITE_TOOLS",
    "READ_TOOLS",
    "TOOL_CONTRACTS",
    "WRITE_TOOLS",
    "AuthRequirement",
    "ToolBoundary",
    "ToolContract",
    "ToolEffect",
    "effect_for",
    "requires_approval",
]
