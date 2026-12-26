"""Authoritative venue registry loader for CACR 2025 / CCF 2026 / ICORE 2026."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VENUES_PATH = REPO_ROOT / "config" / "venues.yaml"

CACR_ORDER = {"A": 0, "B": 1, "C": 2, "—": 3, "-": 3, "": 3}
CCF_ORDER = {"A": 0, "B": 1, "C": 2, "—": 3, "-": 3, "": 3}
CORE_ORDER = {"A*": 0, "A": 1, "B": 2, "Australasian B": 2, "C": 3}


def core_rank_weight(rank: str) -> int:
    if not rank or rank in ("—", "-"):
        return 5
    if rank in CORE_ORDER:
        return CORE_ORDER[rank]
    if rank.startswith("National") or rank.startswith("Australasian"):
        return 4
    return 4


def venue_sort_key(venue: dict[str, Any]) -> tuple[int, int, int, str]:
    """Sort venues by CACR > CCF > CORE > name (reserved for search & future digest)."""
    return (
        CACR_ORDER.get(venue.get("cacr", "—"), 3),
        CCF_ORDER.get(venue.get("ccf", "—"), 3),
        core_rank_weight(venue.get("core", "—")),
        venue.get("name", "").lower(),
    )


def load_venues(path: Path = DEFAULT_VENUES_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data


def get_all_venues(path: Path = DEFAULT_VENUES_PATH) -> list[dict[str, Any]]:
    data = load_venues(path)
    venues: list[dict[str, Any]] = []
    for group in ("preprints", "conferences", "journals"):
        venues.extend(data.get(group, []))
    return venues


def get_venue_map(path: Path = DEFAULT_VENUES_PATH) -> dict[str, dict[str, Any]]:
    return {v["id"]: v for v in get_all_venues(path)}
