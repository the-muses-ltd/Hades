"""MLflow experiment tracking integration."""

from contextlib import contextmanager
from typing import Any, Generator, Optional

import structlog

from hades.config.settings import MLflowSettings, get_settings

logger = structlog.get_logger(__name__)


class ExperimentTracker:
    """MLflow experiment tracking wrapper."""

    def __init__(self, settings: Optional[MLflowSettings] = None) -> None:
        self.settings = settings or get_settings().mlflow
        self._setup()

    def _setup(self) -> None:
        import mlflow

        mlflow.set_tracking_uri(self.settings.tracking_uri)

    @contextmanager
    def start_run(
        self,
        experiment_name: str,
        run_name: Optional[str] = None,
        tags: Optional[dict[str, str]] = None,
    ) -> Generator[Any, None, None]:
        """Context manager for an MLflow run.

        Args:
            experiment_name: Name of the experiment.
            run_name: Optional name for this specific run.
            tags: Optional tags for the run.

        Yields:
            MLflow Run object.
        """
        import mlflow

        mlflow.set_experiment(experiment_name)

        with mlflow.start_run(run_name=run_name, tags=tags) as run:
            logger.info(
                "mlflow_run_started",
                experiment=experiment_name,
                run_id=run.info.run_id,
            )
            yield run
            logger.info(
                "mlflow_run_completed",
                run_id=run.info.run_id,
            )

    @staticmethod
    def log_params(params: dict[str, Any]) -> None:
        """Log parameters to the active MLflow run."""
        import mlflow

        mlflow.log_params(params)

    @staticmethod
    def log_metrics(metrics: dict[str, float], step: Optional[int] = None) -> None:
        """Log metrics to the active MLflow run."""
        import mlflow

        mlflow.log_metrics(metrics, step=step)

    @staticmethod
    def log_artifact(local_path: str, artifact_path: Optional[str] = None) -> None:
        """Log an artifact file to the active MLflow run."""
        import mlflow

        mlflow.log_artifact(local_path, artifact_path)

    @staticmethod
    def log_model(model: Any, artifact_path: str, **kwargs: Any) -> None:
        """Log a model to the active MLflow run."""
        import mlflow

        mlflow.sklearn.log_model(model, artifact_path, **kwargs)

    @staticmethod
    def set_tag(key: str, value: str) -> None:
        """Set a tag on the active MLflow run."""
        import mlflow

        mlflow.set_tag(key, value)
