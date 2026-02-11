from __future__ import annotations

import numpy as np


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.sqrt(np.mean((y_pred - y_true) ** 2)))


def smape(y_true: np.ndarray, y_pred: np.ndarray, *, eps: float = 1e-6) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    denom = np.maximum(np.abs(y_true) + np.abs(y_pred), eps)
    return float(np.mean(2.0 * np.abs(y_pred - y_true) / denom))


def log_mape(y_true_log: np.ndarray, y_pred_log: np.ndarray, *, eps: float = 1e-6) -> float:
    y_true_log = np.asarray(y_true_log, dtype=float)
    y_pred_log = np.asarray(y_pred_log, dtype=float)
    denom = np.maximum(np.abs(y_true_log), eps)
    return float(np.mean(np.abs(y_pred_log - y_true_log) / denom))


def evaluate(y_true: np.ndarray, y_pred: np.ndarray, *, y_true_log: np.ndarray, y_pred_log: np.ndarray) -> dict:
    return {
        "rmse": rmse(y_true, y_pred),
        "smape": smape(y_true, y_pred),
        "log_mape": log_mape(y_true_log, y_pred_log),
    }

