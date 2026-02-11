from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
import lightgbm as lgb
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder

from rental_intel.feature_engineering import normalize_house_type
from rental_intel.model.encoding import LocalityTargetEncoder
from rental_intel.model.metrics import evaluate


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train LightGBM rent model and write artifacts.")
    p.add_argument("--data", required=True, help="Path to cleaned parquet (from prepare step).")
    p.add_argument("--artifacts", required=True, help="Output directory for model artifacts.")
    p.add_argument("--random-state", type=int, default=42)
    p.add_argument("--test-size", type=float, default=0.2)
    p.add_argument(
        "--include-area-rate",
        action="store_true",
        help=(
            "Include `area_rate` as a feature. Note: in this dataset it closely matches rent/area and may leak target."
        ),
    )
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    artifacts_dir = Path(args.artifacts)
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(args.data)
    if "house_type_norm" not in df.columns:
        df["house_type_norm"] = df["house_type"].astype("string").map(normalize_house_type)

    feature_cols = [
        "city",
        "locality",
        "furnishing",
        "house_type_norm",
        "area",
        "beds",
        "bathrooms",
        "balconies",
    ]
    if args.include_area_rate:
        feature_cols.append("area_rate")

    target_col = "log_rent"
    if target_col not in df.columns:
        raise ValueError(f"Expected `{target_col}` in dataset. Run the prepare step first.")

    X = df[feature_cols].copy()
    y = df[target_col].astype(float).copy()

    X_train, X_val, y_train, y_val = train_test_split(
        X,
        y,
        test_size=args.test_size,
        random_state=args.random_state,
        stratify=X["city"].astype(str),
    )

    # Target-encode locality with OOF encoding for training to reduce leakage.
    te = LocalityTargetEncoder(smoothing=20.0, n_splits=5, random_state=args.random_state)
    X_train = X_train.reset_index(drop=True)
    X_val = X_val.reset_index(drop=True)
    y_train = y_train.reset_index(drop=True)
    y_val = y_val.reset_index(drop=True)

    X_train["locality_te"] = te.fit_transform(X_train["locality"], y_train)
    X_val["locality_te"] = te.transform(X_val["locality"])

    cat_cols = ["city", "furnishing", "house_type_norm"]
    num_cols = ["area", "beds", "bathrooms", "balconies", "locality_te"]
    if args.include_area_rate:
        num_cols.append("area_rate")

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=True),
                cat_cols,
            ),
            ("num", "passthrough", num_cols),
        ],
        remainder="drop",
        sparse_threshold=0.3,
    )

    X_train_mat = preprocessor.fit_transform(X_train)
    X_val_mat = preprocessor.transform(X_val)

    model = LGBMRegressor(
        n_estimators=4000,
        learning_rate=0.03,
        num_leaves=64,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=args.random_state,
        n_jobs=-1,
    )

    model.fit(
        X_train_mat,
        y_train,
        eval_set=[(X_val_mat, y_val)],
        eval_metric="rmse",
        callbacks=[
            lgb.early_stopping(stopping_rounds=150, verbose=False),
            lgb.log_evaluation(period=250),
        ],
    )

    best_iter = getattr(model, "best_iteration_", None) or model.n_estimators
    pred_log = model.predict(X_val_mat, num_iteration=best_iter)
    y_true = np.expm1(y_val.to_numpy())
    y_pred = np.expm1(pred_log)

    metrics = evaluate(y_true, y_pred, y_true_log=y_val.to_numpy(), y_pred_log=pred_log)
    sigma_log = float(np.std(y_val.to_numpy() - pred_log))

    # Feature importance
    feature_names = preprocessor.get_feature_names_out()
    importances = model.feature_importances_
    fi = (
        pd.DataFrame({"feature": feature_names, "importance": importances})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )

    # Persist artifacts
    joblib.dump(
        {
            "preprocessor": preprocessor,
            "model": model,
            "sigma_log": sigma_log,
            "best_iteration": int(best_iter),
            "include_area_rate": bool(args.include_area_rate),
        },
        artifacts_dir / "rent_model_lgbm.pkl",
    )
    joblib.dump(te.artifact().__dict__, artifacts_dir / "locality_encoding.pkl")

    meta = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows_train": int(len(X_train)),
        "rows_val": int(len(X_val)),
        "features": feature_cols,
        "target": target_col,
        "metrics": metrics,
        "sigma_log": sigma_log,
        "best_iteration": int(best_iter),
        "include_area_rate": bool(args.include_area_rate),
    }
    (artifacts_dir / "metrics.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    fi.to_csv(artifacts_dir / "feature_importance.csv", index=False)

    # Optional plot (only if matplotlib available)
    try:
        import matplotlib.pyplot as plt

        top = fi.head(20).iloc[::-1]
        plt.figure(figsize=(10, 8))
        plt.barh(top["feature"], top["importance"])
        plt.title("Top Feature Importances (LightGBM)")
        plt.tight_layout()
        plt.savefig(artifacts_dir / "feature_importance.png", dpi=200)
        plt.close()
    except Exception:
        pass

    print("Training complete.")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()

