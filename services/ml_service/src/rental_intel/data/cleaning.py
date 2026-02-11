from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from rental_intel.feature_engineering import normalize_house_type


EXPECTED_COLUMNS = [
    "house_type",
    "locality",
    "city",
    "area",
    "beds",
    "bathrooms",
    "balconies",
    "furnishing",
    "area_rate",
    "rent",
]


@dataclass(frozen=True)
class CleaningConfig:
    min_area: float = 100.0
    max_area: float = 10_000.0
    min_rent: float = 2_000.0
    max_rent: float = 1_500_000.0
    min_rent_per_sqft: float = 5.0
    max_rent_per_sqft: float = 500.0
    min_area_rate_ratio: float = 0.8
    max_area_rate_ratio: float = 1.2


def prepare_dataframe(df: pd.DataFrame, cfg: CleaningConfig) -> tuple[pd.DataFrame, dict]:
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    out = df.copy()
    rows_in = len(out)

    out = out.drop_duplicates()

    for col in ["house_type", "locality", "city", "furnishing"]:
        out[col] = out[col].astype("string").str.strip()

    for col in ["area", "beds", "bathrooms", "balconies", "area_rate", "rent"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    # Basic validity checks
    out = out.replace([np.inf, -np.inf], np.nan).dropna(subset=["area", "rent", "city", "locality"])

    out["rent_per_sqft"] = out["rent"] / out["area"]
    out["log_rent"] = np.log1p(out["rent"])
    out["house_type_norm"] = out["house_type"].fillna("").map(normalize_house_type).astype("string")

    ratio = out["area_rate"] / out["rent_per_sqft"]

    mask = (
        (out["area"] >= cfg.min_area)
        & (out["area"] <= cfg.max_area)
        & (out["rent"] >= cfg.min_rent)
        & (out["rent"] <= cfg.max_rent)
        & (out["rent_per_sqft"] >= cfg.min_rent_per_sqft)
        & (out["rent_per_sqft"] <= cfg.max_rent_per_sqft)
        & (ratio >= cfg.min_area_rate_ratio)
        & (ratio <= cfg.max_area_rate_ratio)
    )

    out = out.loc[mask].reset_index(drop=True)

    # Dtypes
    for col in ["city", "locality", "furnishing", "house_type_norm"]:
        out[col] = out[col].astype("category")
    for col in ["beds", "bathrooms", "balconies"]:
        out[col] = out[col].round().astype("int64")

    report = {
        "rows_in": rows_in,
        "rows_out": int(len(out)),
        "rows_dropped": int(rows_in - len(out)),
        "config": cfg.__dict__,
    }
    return out, report

