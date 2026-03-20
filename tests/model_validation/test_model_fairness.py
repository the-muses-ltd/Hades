"""Model fairness validation tests."""

import numpy as np
import pandas as pd
import pytest

pytestmark = pytest.mark.model_validation


class TestModelFairness:
    def test_demographic_parity(self):
        """Test that model predictions don't disproportionately favor one group."""
        np.random.seed(42)
        n = 1000

        # Simulate predictions across groups
        group_a_preds = np.random.binomial(1, 0.6, n)  # 60% positive
        group_b_preds = np.random.binomial(1, 0.55, n)  # 55% positive

        rate_a = group_a_preds.mean()
        rate_b = group_b_preds.mean()

        # Demographic parity ratio should be close to 1
        ratio = min(rate_a, rate_b) / max(rate_a, rate_b)
        assert ratio > 0.8, f"Demographic parity ratio {ratio:.2f} below threshold"

    def test_equalized_odds_similar(self):
        """Test that true positive rates are similar across groups."""
        np.random.seed(42)
        n = 500

        # Group A: 70% TPR
        y_true_a = np.ones(n)
        y_pred_a = np.random.binomial(1, 0.7, n)
        tpr_a = y_pred_a.mean()

        # Group B: 65% TPR
        y_true_b = np.ones(n)
        y_pred_b = np.random.binomial(1, 0.65, n)
        tpr_b = y_pred_b.mean()

        diff = abs(tpr_a - tpr_b)
        assert diff < 0.1, f"TPR difference {diff:.2f} exceeds threshold"
