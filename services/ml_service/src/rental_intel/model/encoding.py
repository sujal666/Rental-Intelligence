from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold


@dataclass
class TargetEncodingArtifact:
    smoothing: float
    n_splits: int
    random_state: int
    global_mean: float
    mapping: dict[str, float]


class LocalityTargetEncoder:
    def __init__(self, *, smoothing: float = 20.0, n_splits: int = 5, random_state: int = 42) -> None:
        self.smoothing = float(smoothing)
        self.n_splits = int(n_splits)
        self.random_state = int(random_state)
        self._artifact: TargetEncodingArtifact | None = None

    def _fit_mapping(self, x: pd.Series, y: pd.Series) -> TargetEncodingArtifact:
        x = x.astype("string")
        y = y.astype(float)

        global_mean = float(y.mean())
        stats = y.groupby(x).agg(["mean", "count"])
        weight = stats["count"] / (stats["count"] + self.smoothing)
        enc = weight * stats["mean"] + (1.0 - weight) * global_mean
        mapping = {str(k): float(v) for k, v in enc.to_dict().items()}
        return TargetEncodingArtifact(
            smoothing=self.smoothing,
            n_splits=self.n_splits,
            random_state=self.random_state,
            global_mean=global_mean,
            mapping=mapping,
        )

    def fit(self, x: pd.Series, y: pd.Series) -> "LocalityTargetEncoder":
        self._artifact = self._fit_mapping(x, y)
        return self

    def fit_transform(self, x: pd.Series, y: pd.Series) -> np.ndarray:
        x = x.reset_index(drop=True)
        y = y.reset_index(drop=True)

        if len(x) != len(y):
            raise ValueError("x and y must have the same length")

        kf = KFold(n_splits=self.n_splits, shuffle=True, random_state=self.random_state)
        oof = np.empty(len(x), dtype=float)

        for train_idx, val_idx in kf.split(x):
            fold_artifact = self._fit_mapping(x.iloc[train_idx], y.iloc[train_idx])
            mapped = x.iloc[val_idx].astype("string").map(fold_artifact.mapping)
            oof[val_idx] = mapped.fillna(fold_artifact.global_mean).to_numpy(dtype=float)

        # Fit on full data for inference
        self._artifact = self._fit_mapping(x, y)
        return oof

    def transform(self, x: pd.Series) -> np.ndarray:
        if self._artifact is None:
            raise RuntimeError("Encoder is not fitted")
        mapped = x.astype("string").map(self._artifact.mapping)
        return mapped.fillna(self._artifact.global_mean).to_numpy(dtype=float)

    def artifact(self) -> TargetEncodingArtifact:
        if self._artifact is None:
            raise RuntimeError("Encoder is not fitted")
        return self._artifact

