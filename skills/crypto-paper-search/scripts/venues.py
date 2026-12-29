"""Authoritative venue registry loader for CACR 2025 / CCF 2026 / ICORE 2026."""

from __future__ import annotations

import re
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


# Common aliases that appear in ePrint "Publication info" text
PUB_INFO_ALIASES: dict[str, str] = {
    "eurocrypt": "eurocrypt",
    "asiacrypt": "asiacrypt",
    "crypto": "crypto",
    "esorics": "esorics",
    "fse": "fse",
    "fast software encryption": "fse",
    "pkc": "pkc",
    "public key cryptography": "pkc",
    "financial cryptography": "fc",
    "ct-rsa": "ct-rsa",
    "inscrypt": "inscrypt",
    "pqcrypto": "pqcrypto",
    "sac": "sac",
    "selected areas in cryptography": "sac",
    "acns": "acns",
    "acisp": "acisp",
    "isc": "isc",
    "cans": "cans",
    "indocrypt": "indocrypt",
    "icisc": "icisc",
    "africacrypt": "africacrypt",
    "icics": "icics",
    "journal of cryptology": "joc",
    "j. cryptology": "joc",
    "ieee transactions on information theory": "tit",
    "ieee transactions on information forensics and security": "tifs",
    "tifs": "tifs",
    "science china information sciences": "scis",
    "designs, codes and cryptography": "dcc",
    "iet information security": "iet-ifs",
    "information processing letters": "ipl",
    "computers & security": "compsec",
    "journal of information security and applications": "jisa",
    "jisa": "jisa",
    "iacr communications in cryptology": "cic",
    "communications in cryptology": "cic",
    "cryptography and communications": "ccds",
    "transactions on symmetric cryptology": "tosc",
    "tosc": "tosc",
}


def detect_venue_from_pub_info(
    pub_info: str,
    venue_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    """Match an ePrint 'Publication info' string (e.g. 'SAC 2026', 'CRYPTO 2025') to config/venues.yaml."""
    if not pub_info:
        return None
    vmap = venue_map or get_venue_map()
    text = pub_info.lower()

    # Check longer / more specific aliases first to avoid 'crypto' matching 'eurocrypt' or 'pqcrypto'
    for alias in sorted(PUB_INFO_ALIASES.keys(), key=len, reverse=True):
        vid = PUB_INFO_ALIASES[alias]
        # Use strict word boundaries; for short acronyms like 'fc' or 'sac', require standalone token
        if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", text):
            if vid in vmap:
                return vmap[vid]

    # Special careful check for 'FC 202x' (Financial Cryptography) so 'RFC' never matches
    if re.search(r"(?<![a-z0-9])fc\s*['’]?\d{2,4}(?![a-z0-9])", text) and "fc" in vmap:
        return vmap["fc"]
    return None
