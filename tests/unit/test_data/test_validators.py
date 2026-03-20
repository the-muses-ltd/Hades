"""Tests for data validators."""

import pandas as pd
import pytest

from hades.data.validators import DataValidator


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "age": [25, 30, 35, 40, None],
        "income": [50000, 60000, 70000, 80000, 90000],
        "category": ["A", "B", "A", "C", "B"],
    })


class TestDataValidator:
    def test_default_expectations_pass(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df)
        assert result.passed is True

    def test_column_exists_pass(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_to_exist", "kwargs": {"column": "age"}},
        ])
        assert result.passed is True

    def test_column_exists_fail(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_to_exist", "kwargs": {"column": "nonexistent"}},
        ])
        assert result.passed is False

    def test_not_null_pass(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_values_to_not_be_null", "kwargs": {"column": "income"}},
        ])
        assert result.passed is True

    def test_not_null_fail(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_values_to_not_be_null", "kwargs": {"column": "age"}},
        ])
        assert result.passed is False

    def test_not_null_mostly(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_values_to_not_be_null", "kwargs": {"column": "age", "mostly": 0.7}},
        ])
        assert result.passed is True

    def test_values_between(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_values_to_be_between", "kwargs": {"column": "income", "min_value": 0, "max_value": 100000}},
        ])
        assert result.passed is True

    def test_values_in_set(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_column_values_to_be_in_set", "kwargs": {"column": "category", "value_set": ["A", "B", "C"]}},
        ])
        assert result.passed is True

    def test_row_count_between(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df, [
            {"type": "expect_table_row_count_to_be_between", "kwargs": {"min_value": 1, "max_value": 100}},
        ])
        assert result.passed is True

    def test_summary(self, sample_df):
        validator = DataValidator()
        result = validator.validate(sample_df)
        summary = result.summary()
        assert "passed" in summary
        assert "total" in summary
