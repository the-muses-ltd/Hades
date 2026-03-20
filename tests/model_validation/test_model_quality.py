"""Model quality validation tests."""

import numpy as np
import pandas as pd
import pytest

from hades.evaluation.metrics import classification_metrics, compute_psi, regression_metrics


pytestmark = pytest.mark.model_validation


class TestClassificationMetrics:
    def test_perfect_predictions(self):
        y_true = [0, 1, 0, 1, 0]
        y_pred = [0, 1, 0, 1, 0]
        metrics = classification_metrics(y_true, y_pred)
        assert metrics["accuracy"] == 1.0
        assert metrics["f1"] == 1.0

    def test_imperfect_predictions(self):
        y_true = [0, 1, 0, 1, 0]
        y_pred = [0, 0, 0, 1, 1]
        metrics = classification_metrics(y_true, y_pred)
        assert 0 < metrics["accuracy"] < 1.0


class TestRegressionMetrics:
    def test_perfect_predictions(self):
        y_true = [1.0, 2.0, 3.0]
        y_pred = [1.0, 2.0, 3.0]
        metrics = regression_metrics(y_true, y_pred)
        assert metrics["mae"] == 0.0
        assert metrics["r2"] == 1.0

    def test_imperfect_predictions(self):
        y_true = [1.0, 2.0, 3.0]
        y_pred = [1.1, 2.2, 2.8]
        metrics = regression_metrics(y_true, y_pred)
        assert metrics["mae"] > 0


class TestPSI:
    def test_no_drift(self):
        np.random.seed(42)
        ref = pd.Series(np.random.normal(0, 1, 1000))
        cur = pd.Series(np.random.normal(0, 1, 1000))
        psi = compute_psi(ref, cur)
        assert psi < 0.1

    def test_drift_detected(self):
        np.random.seed(42)
        ref = pd.Series(np.random.normal(0, 1, 1000))
        cur = pd.Series(np.random.normal(3, 1, 1000))
        psi = compute_psi(ref, cur)
        assert psi > 0.2
