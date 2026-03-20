"""Feast feature store integration."""

from datetime import datetime
from typing import Any, Optional

import pandas as pd
import structlog

from hades.config.settings import FeastSettings, get_settings

logger = structlog.get_logger(__name__)


class FeatureStoreClient:
    """Client for interacting with the Feast feature store."""

    def __init__(self, settings: Optional[FeastSettings] = None) -> None:
        self.settings = settings or get_settings().feast
        self._store: Any = None

    @property
    def store(self) -> Any:
        """Lazily initialize the Feast FeatureStore."""
        if self._store is None:
            from feast import FeatureStore

            self._store = FeatureStore(repo_path=self.settings.repo_path)
        return self._store

    def get_online_features(
        self,
        feature_refs: list[str],
        entity_rows: list[dict[str, Any]],
    ) -> pd.DataFrame:
        """Retrieve online features for real-time inference.

        Args:
            feature_refs: List of feature references (e.g., "driver_stats:conv_rate").
            entity_rows: List of entity key-value dicts.

        Returns:
            DataFrame with requested features.
        """
        logger.info(
            "fetching_online_features",
            num_features=len(feature_refs),
            num_entities=len(entity_rows),
        )
        response = self.store.get_online_features(
            features=feature_refs,
            entity_rows=entity_rows,
        )
        return response.to_df()

    def get_historical_features(
        self,
        feature_refs: list[str],
        entity_df: pd.DataFrame,
    ) -> pd.DataFrame:
        """Retrieve historical features for training.

        Args:
            feature_refs: List of feature references.
            entity_df: DataFrame with entity keys and event timestamps.

        Returns:
            DataFrame with historical features joined to entity data.
        """
        logger.info(
            "fetching_historical_features",
            num_features=len(feature_refs),
            num_entities=len(entity_df),
        )
        job = self.store.get_historical_features(
            features=feature_refs,
            entity_df=entity_df,
        )
        return job.to_df()

    def materialize(
        self,
        start_date: datetime,
        end_date: datetime,
        feature_views: Optional[list[str]] = None,
    ) -> None:
        """Materialize features to the online store.

        Args:
            start_date: Start of materialization window.
            end_date: End of materialization window.
            feature_views: Specific feature views to materialize (all if None).
        """
        logger.info(
            "materializing_features",
            start=start_date.isoformat(),
            end=end_date.isoformat(),
            views=feature_views,
        )
        self.store.materialize(
            start_date=start_date,
            end_date=end_date,
            feature_views=feature_views,
        )

    def apply(self) -> None:
        """Apply feature store definitions (register feature views, entities)."""
        logger.info("applying_feature_store_definitions")
        self.store.apply()
