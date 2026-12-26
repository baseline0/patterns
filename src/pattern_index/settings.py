"""Typed environment settings for pattern-index."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Environment-backed configuration for the pattern-index HTTP server."""

    data_dir: Path = Path("/data")
    fleet_api_key: str = ""

    @classmethod
    def from_env(cls) -> Settings:
        """Load settings from process environment variables."""
        return cls(
            data_dir=Path(os.environ.get("FLEET_DATA_DIR", "/data")),
            fleet_api_key=os.environ.get("FLEET_API_KEY") or "",
        )
