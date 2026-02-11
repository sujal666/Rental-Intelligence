from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def _format_inr(value: float) -> str:
    try:
        v = float(value)
    except Exception:
        return "N/A"
    return f"INR {v:,.0f}"


def _build_city_doc(df: pd.DataFrame, city: str) -> dict:
    cdf = df[df["city"].astype(str) == city].copy()
    cdf["rent_per_sqft"] = cdf["rent"] / cdf["area"]

    by_furn = (
        cdf.groupby(cdf["furnishing"].astype(str))["rent_per_sqft"]
        .median()
        .sort_values(ascending=False)
    )
    furn_lines = [f"- {k}: median {v:.1f} INR/sqft" for k, v in by_furn.items()]

    beds_med = cdf.groupby(cdf["beds"].astype(int))["rent"].median().sort_index().to_dict()
    beds_lines = [
        f"- {int(b)} BHK: median {_format_inr(r)}"
        for b, r in list(beds_med.items())[:6]
    ]

    top_localities = (
        cdf.groupby(cdf["locality"].astype(str))["rent_per_sqft"]
        .median()
        .sort_values(ascending=False)
        .head(8)
    )
    top_locality_lines = [f"- {loc}: {v:.1f} INR/sqft" for loc, v in top_localities.items()]

    text = "\n".join(
        [
            f"{city} — Rental Market Snapshot",
            f"Listings: {len(cdf):,}",
            f"Median rent: {_format_inr(cdf['rent'].median())}",
            f"Median rent per sqft: {cdf['rent_per_sqft'].median():.1f} INR/sqft",
            "",
            "Median rent per sqft by furnishing:",
            *furn_lines,
            "",
            "Median rent by BHK:",
            *beds_lines,
            "",
            "Top localities by median rent per sqft:",
            *top_locality_lines,
        ]
    )

    stats = {
        "listings": int(len(cdf)),
        "median_rent": float(cdf["rent"].median()),
        "median_rent_per_sqft": float(cdf["rent_per_sqft"].median()),
        "median_rpsf_by_furnishing": {str(k): float(v) for k, v in by_furn.to_dict().items()},
        "median_rent_by_beds": {str(int(k)): float(v) for k, v in beds_med.items()},
    }
    return {"id": f"city:{city}", "type": "city", "city": city, "text": text, "stats": stats}


def _build_locality_doc(df: pd.DataFrame, city: str, locality: str) -> dict:
    ldf = df[(df["city"].astype(str) == city) & (df["locality"].astype(str) == locality)].copy()
    ldf["rent_per_sqft"] = ldf["rent"] / ldf["area"]

    beds_dist = ldf["beds"].astype(int).value_counts().sort_index()
    beds_lines = [f"- {int(b)} BHK: {int(n):,} listings" for b, n in beds_dist.items()]

    text = "\n".join(
        [
            f"{locality}, {city} — Locality Snapshot",
            f"Listings: {len(ldf):,}",
            f"Median rent: {_format_inr(ldf['rent'].median())}",
            f"Median rent per sqft: {ldf['rent_per_sqft'].median():.1f} INR/sqft",
            "",
            "BHK distribution:",
            *beds_lines,
        ]
    )
    return {
        "id": f"locality:{city}:{locality}",
        "type": "locality",
        "city": city,
        "locality": locality,
        "text": text,
        "stats": {
            "listings": int(len(ldf)),
            "median_rent": float(ldf["rent"].median()),
            "median_rent_per_sqft": float(ldf["rent_per_sqft"].median()),
            "beds_counts": {str(int(k)): int(v) for k, v in beds_dist.to_dict().items()},
        },
    }


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build insight documents (JSONL) from cleaned parquet.")
    p.add_argument("--data", required=True, help="Path to cleaned parquet.")
    p.add_argument("--out", required=True, help="Output JSONL path.")
    p.add_argument("--min-locality-listings", type=int, default=25)
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    df = pd.read_parquet(args.data)

    required = {"city", "locality", "area", "rent", "beds", "furnishing"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Missing columns in parquet: {missing}")

    docs: list[dict] = []
    cities = sorted(df["city"].astype(str).unique().tolist())

    docs.append(
        {
            "id": "dataset:overview",
            "type": "overview",
            "text": "\n".join(
                [
                    "Indian Rental Housing Dataset — Overview",
                    f"Total listings: {len(df):,}",
                    f"Cities: {', '.join(cities)}",
                    f"Median rent: {_format_inr(df['rent'].median())}",
                ]
            ),
            "stats": {
                "total_listings": int(len(df)),
                "cities": cities,
                "median_rent": float(df["rent"].median()),
            },
        }
    )

    for city in cities:
        docs.append(_build_city_doc(df, city))

        cdf = df[df["city"].astype(str) == city]
        by_loc = cdf.groupby(cdf["locality"].astype(str)).size().sort_values(ascending=False)
        eligible = by_loc[by_loc >= int(args.min_locality_listings)].index.tolist()
        for locality in eligible:
            docs.append(_build_locality_doc(df, city, str(locality)))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for doc in docs:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")

    print(f"Wrote: {out_path} ({len(docs)} docs)")


if __name__ == "__main__":
    main()
