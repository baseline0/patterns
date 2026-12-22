#!/usr/bin/env python3
"""Fetch quantum computing focused ETFs using the ETF finder toolbox.

This script demonstrates integration with the toolboxes/scrapers module
to discover ETFs that track quantum computing companies.

## Specification Map

| Rule or Invariant | Authority | Enforcement |
|---|---|---|
| The toolbox is an installed dependency: the script never mutates `sys.path` | Repository import boundary (no sibling-repo path hacks) | `tests/unit/test_quantum_investing.py::test_fetch_etfs_does_not_mutate_sys_path` |
| `main` receives its toolbox; only the CLI entry point constructs the concrete one | Dependency-injection intent in this module | `main(toolbox)` signature + `tests/unit/test_quantum_investing.py::test_fetch_etfs_main_uses_the_injected_toolbox` |
"""

import asyncio

from toolboxes.scrapers import ETFFinderToolbox


async def main(toolbox: ETFFinderToolbox) -> None:
    """Fetch and display quantum computing ETFs with the injected toolbox."""
    print("🔬 Quantum Computing ETF Finder")
    print("=" * 50)
    print()

    # Search for quantum computing ETFs
    query = {
        "theme": "quantum computing",
        "focus": "quantum_specific",
        "min_aum": 0,
    }

    print(f"📊 Searching for ETFs: {query['theme']}")
    print()

    result = await toolbox.execute(query)

    if result.success:
        print(f"✓ Found {result.metadata.get('count', 0)} ETFs")
        print()

        if result.data:
            for etf in result.data:
                print(f"  {etf['ticker']:<10} | {etf['name']:<40}")
                if etf.get("price_usd"):
                    print(f"             Price: ${etf['price_usd']:.2f}")
                if etf.get("aum_millions"):
                    print(f"             AUM: ${etf['aum_millions']:.1f}M")
                print(f"             Focus: {etf['focus']}")
                print()
    else:
        print(f"✗ Error: {result.error}")
        print(f"  Metadata: {result.metadata}")

    print()
    print(f"Data source: {result.data[0].get('data_source') if result.data else 'N/A'}")
    print(f"yfinance available: {result.metadata.get('yfinance_available')}")


if __name__ == "__main__":
    asyncio.run(main(ETFFinderToolbox()))
