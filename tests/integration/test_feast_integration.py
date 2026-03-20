"""Feast feature store integration tests."""

import pytest

pytestmark = pytest.mark.integration


class TestFeastIntegration:
    @pytest.mark.skip(reason="Requires running Feast server and Redis")
    def test_feast_connection(self):
        """Test connection to Feast feature store."""
        from feast import FeatureStore
        store = FeatureStore(repo_path="feature_store/")
        feature_views = store.list_feature_views()
        assert isinstance(feature_views, list)
