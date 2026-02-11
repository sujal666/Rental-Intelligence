from __future__ import annotations

import re


_HOUSE_TYPE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Builder Floor", re.compile(r"builder\s*floor", re.IGNORECASE)),
    ("Studio", re.compile(r"\bstudio\b", re.IGNORECASE)),
    ("Penthouse", re.compile(r"\bpenthouse\b", re.IGNORECASE)),
    ("Farmhouse", re.compile(r"farm\s*house", re.IGNORECASE)),
    ("Row House", re.compile(r"row\s*house", re.IGNORECASE)),
    ("Villa", re.compile(r"\bvilla\b", re.IGNORECASE)),
    ("PG", re.compile(r"\bpg\b", re.IGNORECASE)),
    ("Office", re.compile(r"\boffice\b", re.IGNORECASE)),
    ("Showroom", re.compile(r"\bshowroom\b", re.IGNORECASE)),
    ("Shop", re.compile(r"\bshop\b", re.IGNORECASE)),
    ("Warehouse", re.compile(r"\bwarehouse\b", re.IGNORECASE)),
    ("Flat", re.compile(r"\b(flat|apartment)\b", re.IGNORECASE)),
    ("House", re.compile(r"\bhouse\b", re.IGNORECASE)),
]


def normalize_house_type(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return "Other"
    for label, pattern in _HOUSE_TYPE_PATTERNS:
        if pattern.search(value):
            return label
    return "Other"

