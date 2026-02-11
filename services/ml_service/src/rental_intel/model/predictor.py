from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from rental_intel.feature_engineering import normalize_house_type


@dataclass(frozen=True)
class Prediction:
    predicted_rent: float
    lower_rent: float
    upper_rent: float
    predicted_log_rent: float
    sigma_log: float


class RentPredictor:
    def __init__(self, artifacts_dir: str | Path) -> None:
        artifacts_dir = Path(artifacts_dir)
        model_path = artifacts_dir / "rent_model_lgbm.pkl"
        enc_path = artifacts_dir / "locality_encoding.pkl"

        payload = joblib.load(model_path)
        self._preprocessor = payload["preprocessor"]
        self._model = payload["model"]
        self._sigma_log = float(payload["sigma_log"])
        self._best_iteration = int(payload.get("best_iteration") or getattr(self._model, "best_iteration_", 0) or 0)
        self._include_area_rate = bool(payload.get("include_area_rate", False))

        enc = joblib.load(enc_path)
        self._locality_global_mean = float(enc["global_mean"])
        self._locality_mapping = {str(k): float(v) for k, v in enc["mapping"].items()}

    @property
    def include_area_rate(self) -> bool:
        return self._include_area_rate

    def predict(self, features: dict) -> Prediction:
        row = {
            "city": str(features["city"]).strip(),
            "locality": str(features["locality"]).strip(),
            "furnishing": str(features["furnishing"]).strip(),
            "house_type_norm": normalize_house_type(str(features.get("house_type", ""))),
            "area": float(features["area"]),
            "beds": int(features["beds"]),
            "bathrooms": int(features["bathrooms"]),
            "balconies": int(features["balconies"]),
        }
        if self._include_area_rate:
            row["area_rate"] = float(features["area_rate"])

        locality_te = self._locality_mapping.get(row["locality"], self._locality_global_mean)
        row["locality_te"] = float(locality_te)

        X = pd.DataFrame([row])
        X_mat = self._preprocessor.transform(X)
        best_iter = self._best_iteration or getattr(self._model, "best_iteration_", None) or None
        pred_log = float(self._model.predict(X_mat, num_iteration=best_iter)[0])

        pred_rent = float(np.expm1(pred_log))
        z = 1.96
        lower = float(np.expm1(pred_log - z * self._sigma_log))
        upper = float(np.expm1(pred_log + z * self._sigma_log))

        return Prediction(
            predicted_rent=pred_rent,
            lower_rent=max(0.0, lower),
            upper_rent=max(0.0, upper),
            predicted_log_rent=pred_log,
            sigma_log=self._sigma_log,
        )

    @staticmethod
    def pricing_status(*, predicted_rent: float, actual_rent: float) -> dict:
        predicted = float(predicted_rent)
        actual = float(actual_rent)
        residual = actual - predicted
        percent_diff = residual / predicted if predicted > 0 else 0.0

        if percent_diff < -0.15:
            status = "Underpriced"
        elif percent_diff > 0.15:
            status = "Overpriced"
        else:
            status = "Fair"

        return {
            "predicted_rent": predicted,
            "actual_rent": actual,
            "status": status,
            "deviation_percent": percent_diff,
        }
