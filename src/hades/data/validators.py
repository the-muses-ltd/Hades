"""Data validation using Great Expectations."""

from typing import Any, Optional

import pandas as pd
import structlog

logger = structlog.get_logger(__name__)


class DataValidator:
    """Validates data quality using Great Expectations."""

    def __init__(self, expectation_suite_name: str = "default") -> None:
        self.suite_name = expectation_suite_name

    def validate(
        self,
        data: pd.DataFrame,
        expectations: Optional[list[dict[str, Any]]] = None,
    ) -> "ValidationResult":
        """Validate a DataFrame against a set of expectations.

        Args:
            data: The DataFrame to validate.
            expectations: List of expectation configs. Each dict has:
                - type: expectation type (e.g., "expect_column_to_exist")
                - kwargs: expectation parameters

        Returns:
            ValidationResult with pass/fail status and details.
        """
        if expectations is None:
            expectations = self._get_default_expectations(data)

        results: list[dict[str, Any]] = []
        all_passed = True

        for expectation in expectations:
            exp_type = expectation["type"]
            exp_kwargs = expectation.get("kwargs", {})

            try:
                passed = self._run_expectation(data, exp_type, exp_kwargs)
                results.append({
                    "expectation": exp_type,
                    "kwargs": exp_kwargs,
                    "passed": passed,
                })
                if not passed:
                    all_passed = False
                    logger.warning(
                        "expectation_failed",
                        expectation=exp_type,
                        kwargs=exp_kwargs,
                    )
            except Exception as e:
                results.append({
                    "expectation": exp_type,
                    "kwargs": exp_kwargs,
                    "passed": False,
                    "error": str(e),
                })
                all_passed = False
                logger.error(
                    "expectation_error",
                    expectation=exp_type,
                    error=str(e),
                )

        return ValidationResult(passed=all_passed, results=results)

    def _run_expectation(
        self, data: pd.DataFrame, exp_type: str, kwargs: dict[str, Any]
    ) -> bool:
        """Run a single expectation against the data."""
        if exp_type == "expect_column_to_exist":
            return kwargs["column"] in data.columns

        elif exp_type == "expect_column_values_to_not_be_null":
            column = kwargs["column"]
            mostly = kwargs.get("mostly", 1.0)
            non_null_ratio = data[column].notna().mean()
            return non_null_ratio >= mostly

        elif exp_type == "expect_column_values_to_be_between":
            column = kwargs["column"]
            min_val = kwargs.get("min_value")
            max_val = kwargs.get("max_value")
            values = data[column].dropna()
            if min_val is not None and values.min() < min_val:
                return False
            if max_val is not None and values.max() > max_val:
                return False
            return True

        elif exp_type == "expect_column_values_to_be_in_set":
            column = kwargs["column"]
            value_set = set(kwargs["value_set"])
            return data[column].dropna().isin(value_set).all()

        elif exp_type == "expect_table_row_count_to_be_between":
            min_val = kwargs.get("min_value", 0)
            max_val = kwargs.get("max_value", float("inf"))
            return min_val <= len(data) <= max_val

        elif exp_type == "expect_column_mean_to_be_between":
            column = kwargs["column"]
            min_val = kwargs.get("min_value")
            max_val = kwargs.get("max_value")
            mean = data[column].mean()
            if min_val is not None and mean < min_val:
                return False
            if max_val is not None and mean > max_val:
                return False
            return True

        else:
            raise ValueError(f"Unknown expectation type: {exp_type}")

    def _get_default_expectations(
        self, data: pd.DataFrame
    ) -> list[dict[str, Any]]:
        """Generate default expectations based on data schema."""
        expectations: list[dict[str, Any]] = []

        # Expect all columns to exist
        for col in data.columns:
            expectations.append({
                "type": "expect_column_to_exist",
                "kwargs": {"column": col},
            })

        # Expect at least 1 row
        expectations.append({
            "type": "expect_table_row_count_to_be_between",
            "kwargs": {"min_value": 1},
        })

        return expectations


class ValidationResult:
    """Result of a data validation run."""

    def __init__(
        self, passed: bool, results: list[dict[str, Any]]
    ) -> None:
        self.passed = passed
        self.results = results

    @property
    def num_expectations(self) -> int:
        return len(self.results)

    @property
    def num_passed(self) -> int:
        return sum(1 for r in self.results if r["passed"])

    @property
    def num_failed(self) -> int:
        return self.num_expectations - self.num_passed

    def summary(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "total": self.num_expectations,
            "passed_count": self.num_passed,
            "failed_count": self.num_failed,
            "results": self.results,
        }
