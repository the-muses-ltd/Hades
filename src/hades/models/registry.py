"""MLflow Model Registry integration."""

from typing import Any, Optional

import structlog

from hades.config.settings import MLflowSettings, get_settings

logger = structlog.get_logger(__name__)


class ModelRegistry:
    """Wrapper around MLflow Model Registry for model lifecycle management."""

    def __init__(self, settings: Optional[MLflowSettings] = None) -> None:
        self.settings = settings or get_settings().mlflow
        self._setup_mlflow()

    def _setup_mlflow(self) -> None:
        import mlflow

        mlflow.set_tracking_uri(self.settings.tracking_uri)
        if self.settings.registry_uri:
            mlflow.set_registry_uri(self.settings.registry_uri)

    def register_model(
        self,
        model_uri: str,
        name: str,
        tags: Optional[dict[str, str]] = None,
    ) -> Any:
        """Register a model in the MLflow Model Registry.

        Args:
            model_uri: URI of the model artifact (e.g., "runs:/<run_id>/model").
            name: Registered model name.
            tags: Optional tags for the model version.

        Returns:
            ModelVersion object.
        """
        import mlflow

        logger.info("registering_model", name=name, uri=model_uri)
        result = mlflow.register_model(model_uri=model_uri, name=name, tags=tags)
        logger.info(
            "model_registered",
            name=name,
            version=result.version,
        )
        return result

    def transition_model_stage(
        self,
        name: str,
        version: str,
        stage: str,
    ) -> Any:
        """Transition a model version to a new stage.

        Args:
            name: Registered model name.
            version: Model version number.
            stage: Target stage (Staging, Production, Archived).
        """
        from mlflow.tracking import MlflowClient

        client = MlflowClient(tracking_uri=self.settings.tracking_uri)
        logger.info(
            "transitioning_model",
            name=name,
            version=version,
            stage=stage,
        )
        return client.transition_model_version_stage(
            name=name, version=version, stage=stage
        )

    def get_latest_version(
        self, name: str, stages: Optional[list[str]] = None
    ) -> Any:
        """Get the latest model version for a registered model.

        Args:
            name: Registered model name.
            stages: Filter by stages (e.g., ["Production"]).

        Returns:
            Latest ModelVersion or None.
        """
        from mlflow.tracking import MlflowClient

        client = MlflowClient(tracking_uri=self.settings.tracking_uri)
        versions = client.get_latest_versions(name, stages=stages)
        if versions:
            return versions[0]
        return None

    def load_model(self, model_uri: str) -> Any:
        """Load a model from the registry.

        Args:
            model_uri: Model URI (e.g., "models:/my-model/Production").

        Returns:
            Loaded model object.
        """
        import mlflow

        logger.info("loading_model", uri=model_uri)
        return mlflow.pyfunc.load_model(model_uri)

    def list_models(self) -> list[Any]:
        """List all registered models."""
        from mlflow.tracking import MlflowClient

        client = MlflowClient(tracking_uri=self.settings.tracking_uri)
        return list(client.search_registered_models())
