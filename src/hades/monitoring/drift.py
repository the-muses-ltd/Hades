"""Data and model drift detection with automated retraining triggers."""

from typing import Any, Optional

import pandas as pd
import structlog

from hades.config.settings import MonitoringSettings, get_settings
from hades.evaluation.metrics import compute_psi
from hades.evaluation.reports import ReportGenerator

logger = structlog.get_logger(__name__)


class DriftDetector:
    """Monitors data and model drift, triggers retraining when needed."""

    def __init__(self, settings: Optional[MonitoringSettings] = None) -> None:
        self.settings = settings or get_settings().monitoring
        self.report_generator = ReportGenerator()

    def check_data_drift(
        self,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame,
        feature_columns: Optional[list[str]] = None,
    ) -> "DriftResult":
        """Check for data drift between reference and current datasets.

        Args:
            reference_data: Training/reference dataset.
            current_data: Production/current dataset.
            feature_columns: Specific columns to check (all numeric if None).

        Returns:
            DriftResult with per-column and overall drift status.
        """
        if feature_columns:
            ref = reference_data[feature_columns]
            cur = current_data[feature_columns]
        else:
            ref = reference_data.select_dtypes(include=["number"])
            cur = current_data.select_dtypes(include=["number"])

        column_drift: dict[str, dict[str, Any]] = {}
        for col in ref.columns:
            if col in cur.columns:
                psi = compute_psi(ref[col], cur[col])
                column_drift[col] = {
                    "psi": psi,
                    "drifted": psi > self.settings.drift_threshold_psi,
                }

        drifted_columns = [c for c, v in column_drift.items() if v["drifted"]]
        overall_drift = len(drifted_columns) > 0

        result = DriftResult(
            drift_detected=overall_drift,
            column_drift=column_drift,
            drifted_columns=drifted_columns,
            drift_type="data",
        )

        logger.info(
            "data_drift_check_complete",
            drift_detected=overall_drift,
            num_drifted=len(drifted_columns),
            total_columns=len(column_drift),
        )

        return result

    def check_model_drift(
        self,
        reference_metrics: dict[str, float],
        current_metrics: dict[str, float],
        primary_metric: str = "accuracy",
    ) -> "DriftResult":
        """Check for model performance degradation.

        Args:
            reference_metrics: Baseline model metrics.
            current_metrics: Current model metrics.
            primary_metric: Metric to monitor for degradation.

        Returns:
            DriftResult with performance comparison.
        """
        ref_value = reference_metrics.get(primary_metric, 0)
        cur_value = current_metrics.get(primary_metric, 0)
        drop = ref_value - cur_value

        drifted = drop > self.settings.drift_threshold_accuracy_drop

        result = DriftResult(
            drift_detected=drifted,
            column_drift={},
            drifted_columns=[],
            drift_type="model",
            metadata={
                "reference_metric": ref_value,
                "current_metric": cur_value,
                "metric_drop": drop,
                "threshold": self.settings.drift_threshold_accuracy_drop,
                "primary_metric": primary_metric,
            },
        )

        logger.info(
            "model_drift_check_complete",
            drift_detected=drifted,
            metric=primary_metric,
            reference=ref_value,
            current=cur_value,
            drop=drop,
        )

        return result

    def should_retrain(self, drift_result: "DriftResult") -> bool:
        """Determine if retraining should be triggered.

        Args:
            drift_result: Result from a drift check.

        Returns:
            True if retraining should be triggered.
        """
        if not self.settings.enable_auto_retrain:
            return False
        return drift_result.drift_detected


class DriftResult:
    """Result of a drift detection check."""

    def __init__(
        self,
        drift_detected: bool,
        column_drift: dict[str, dict[str, Any]],
        drifted_columns: list[str],
        drift_type: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        self.drift_detected = drift_detected
        self.column_drift = column_drift
        self.drifted_columns = drifted_columns
        self.drift_type = drift_type
        self.metadata = metadata or {}

    def summary(self) -> dict[str, Any]:
        return {
            "drift_detected": self.drift_detected,
            "drift_type": self.drift_type,
            "num_drifted_columns": len(self.drifted_columns),
            "drifted_columns": self.drifted_columns,
            "metadata": self.metadata,
        }
