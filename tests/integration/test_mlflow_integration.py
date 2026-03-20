"""MLflow integration tests."""

import pytest

pytestmark = pytest.mark.integration


class TestMLflowIntegration:
    @pytest.mark.skip(reason="Requires running MLflow server")
    def test_mlflow_connection(self):
        """Test connection to MLflow tracking server."""
        import mlflow
        mlflow.set_tracking_uri("http://localhost:5000")
        experiments = mlflow.search_experiments()
        assert isinstance(experiments, list)
