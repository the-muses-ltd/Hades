"""Model evaluation metrics."""

from typing import Any

import numpy as np
import pandas as pd
import structlog

logger = structlog.get_logger(__name__)


def classification_metrics(
    y_true: Any, y_pred: Any, average: str = "weighted"
) -> dict[str, float]:
    """Compute classification metrics.

    Args:
        y_true: True labels.
        y_pred: Predicted labels.
        average: Averaging strategy for multi-class.

    Returns:
        Dictionary of metric name -> value.
    """
    from sklearn.metrics import (
        accuracy_score,
        f1_score,
        precision_score,
        recall_score,
    )

    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, average=average, zero_division=0),
        "recall": recall_score(y_true, y_pred, average=average, zero_division=0),
        "f1": f1_score(y_true, y_pred, average=average, zero_division=0),
    }


def regression_metrics(y_true: Any, y_pred: Any) -> dict[str, float]:
    """Compute regression metrics.

    Args:
        y_true: True values.
        y_pred: Predicted values.

    Returns:
        Dictionary of metric name -> value.
    """
    from sklearn.metrics import (
        mean_absolute_error,
        mean_squared_error,
        r2_score,
    )

    return {
        "mae": mean_absolute_error(y_true, y_pred),
        "mse": mean_squared_error(y_true, y_pred),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": r2_score(y_true, y_pred),
    }


def compute_psi(
    reference: pd.Series, current: pd.Series, buckets: int = 10
) -> float:
    """Compute Population Stability Index (PSI) for drift detection.

    PSI < 0.1: No significant change
    PSI 0.1-0.2: Moderate change
    PSI > 0.2: Significant change

    Args:
        reference: Reference (training) distribution.
        current: Current (production) distribution.
        buckets: Number of buckets for discretization.

    Returns:
        PSI value.
    """
    # Create buckets based on reference distribution
    breakpoints = np.linspace(
        min(reference.min(), current.min()),
        max(reference.max(), current.max()),
        buckets + 1,
    )

    ref_counts = np.histogram(reference, bins=breakpoints)[0]
    cur_counts = np.histogram(current, bins=breakpoints)[0]

    # Avoid division by zero
    ref_pct = (ref_counts + 1) / (len(reference) + buckets)
    cur_pct = (cur_counts + 1) / (len(current) + buckets)

    psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
    return psi
