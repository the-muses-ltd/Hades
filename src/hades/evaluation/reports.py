"""Evidently AI report generation for model monitoring."""

from typing import Any, Optional

import pandas as pd
import structlog

logger = structlog.get_logger(__name__)


class ReportGenerator:
    """Generates model performance and data drift reports using Evidently."""

    def generate_data_drift_report(
        self,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame,
        column_mapping: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Generate a data drift report comparing reference and current data.

        Args:
            reference_data: Training/reference dataset.
            current_data: Production/current dataset.
            column_mapping: Optional column mapping for Evidently.

        Returns:
            Report results as a dictionary.
        """
        try:
            from evidently.metric_preset import DataDriftPreset
            from evidently.report import Report

            report = Report(metrics=[DataDriftPreset()])

            col_map = None
            if column_mapping:
                from evidently import ColumnMapping

                col_map = ColumnMapping(**column_mapping)

            report.run(
                reference_data=reference_data,
                current_data=current_data,
                column_mapping=col_map,
            )

            result = report.as_dict()
            logger.info(
                "data_drift_report_generated",
                num_columns=len(reference_data.columns),
            )
            return result

        except ImportError:
            logger.warning("evidently_not_installed, using fallback drift check")
            return self._fallback_drift_check(reference_data, current_data)

    def generate_model_performance_report(
        self,
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame,
        target_column: str,
        prediction_column: str,
    ) -> dict[str, Any]:
        """Generate a model performance report.

        Args:
            reference_data: Reference dataset with predictions.
            current_data: Current dataset with predictions.
            target_column: Name of the target column.
            prediction_column: Name of the prediction column.

        Returns:
            Report results as a dictionary.
        """
        try:
            from evidently import ColumnMapping
            from evidently.metric_preset import (
                ClassificationPreset,
                RegressionPreset,
            )
            from evidently.report import Report

            col_mapping = ColumnMapping(
                target=target_column,
                prediction=prediction_column,
            )

            # Detect task type
            n_unique = reference_data[target_column].nunique()
            if n_unique <= 20:
                preset = ClassificationPreset()
            else:
                preset = RegressionPreset()

            report = Report(metrics=[preset])
            report.run(
                reference_data=reference_data,
                current_data=current_data,
                column_mapping=col_mapping,
            )

            result = report.as_dict()
            logger.info("model_performance_report_generated")
            return result

        except ImportError:
            logger.warning("evidently_not_installed_for_performance_report")
            return {"error": "evidently not installed"}

    def _fallback_drift_check(
        self,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> dict[str, Any]:
        """Simple drift check without Evidently."""
        from hades.evaluation.metrics import compute_psi

        drift_results: dict[str, Any] = {"columns": {}}
        numeric_cols = reference.select_dtypes(include=["number"]).columns

        for col in numeric_cols:
            if col in current.columns:
                psi = compute_psi(reference[col], current[col])
                drift_results["columns"][col] = {
                    "psi": psi,
                    "drifted": psi > 0.2,
                }

        drifted_cols = [
            c for c, v in drift_results["columns"].items() if v.get("drifted", False)
        ]
        drift_results["dataset_drift"] = len(drifted_cols) > 0
        drift_results["num_drifted_columns"] = len(drifted_cols)

        return drift_results
