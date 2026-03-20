"""Shared test fixtures."""

import pandas as pd
import pytest


@pytest.fixture
def sample_tabular_data():
    """Generate sample tabular data for testing."""
    import numpy as np
    np.random.seed(42)
    n = 200
    return pd.DataFrame({
        "feature1": np.random.randn(n),
        "feature2": np.random.randn(n) * 10 + 50,
        "feature3": np.random.randint(0, 5, n),
        "target": np.random.randint(0, 2, n),
    })


@pytest.fixture
def sample_drift_data():
    """Generate data with drift for testing."""
    import numpy as np
    np.random.seed(42)
    n = 200
    reference = pd.DataFrame({
        "feature1": np.random.normal(0, 1, n),
        "feature2": np.random.normal(50, 10, n),
    })
    # Shifted distribution (drift)
    current = pd.DataFrame({
        "feature1": np.random.normal(2, 1, n),  # Mean shifted
        "feature2": np.random.normal(50, 10, n),  # No drift
    })
    return reference, current
