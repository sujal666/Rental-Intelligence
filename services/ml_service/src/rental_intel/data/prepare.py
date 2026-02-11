from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from rental_intel.data.cleaning import CleaningConfig, prepare_dataframe


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Clean raw rental CSV and write a training-ready parquet.")
    p.add_argument("--input", required=True, help="Path to raw CSV dataset.")
    p.add_argument("--out", required=True, help="Output parquet path.")
    p.add_argument("--min-area", type=float, default=CleaningConfig.min_area)
    p.add_argument("--max-area", type=float, default=CleaningConfig.max_area)
    p.add_argument("--min-rent", type=float, default=CleaningConfig.min_rent)
    p.add_argument("--max-rent", type=float, default=CleaningConfig.max_rent)
    p.add_argument("--min-rpsf", type=float, default=CleaningConfig.min_rent_per_sqft)
    p.add_argument("--max-rpsf", type=float, default=CleaningConfig.max_rent_per_sqft)
    p.add_argument("--min-aratio", type=float, default=CleaningConfig.min_area_rate_ratio)
    p.add_argument("--max-aratio", type=float, default=CleaningConfig.max_area_rate_ratio)
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    cfg = CleaningConfig(
        min_area=args.min_area,
        max_area=args.max_area,
        min_rent=args.min_rent,
        max_rent=args.max_rent,
        min_rent_per_sqft=args.min_rpsf,
        max_rent_per_sqft=args.max_rpsf,
        min_area_rate_ratio=args.min_aratio,
        max_area_rate_ratio=args.max_aratio,
    )

    df = pd.read_csv(args.input)
    cleaned, report = prepare_dataframe(df, cfg)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_parquet(out_path, index=False)

    report_path = out_path.with_suffix(".report.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Wrote: {out_path} ({len(cleaned)} rows)")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()

