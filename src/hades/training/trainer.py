"""Generic training loop abstraction."""

from dataclasses import dataclass, field
from typing import Any, Optional

import structlog

from hades.models.base import BaseModel

logger = structlog.get_logger(__name__)


@dataclass
class TrainingConfig:
    """Configuration for a training run."""

    model_name: str
    experiment_name: str
    max_epochs: int = 100
    early_stopping_patience: int = 10
    early_stopping_metric: str = "val_score"
    early_stopping_mode: str = "max"  # "max" or "min"
    log_to_mlflow: bool = True
    tags: dict[str, str] = field(default_factory=dict)
    hyperparams: dict[str, Any] = field(default_factory=dict)


@dataclass
class TrainingResult:
    """Result of a training run."""

    metrics: dict[str, float]
    model_path: Optional[str] = None
    run_id: Optional[str] = None
    model_uri: Optional[str] = None


class Trainer:
    """Orchestrates model training with experiment tracking and early stopping."""

    def __init__(self, config: TrainingConfig) -> None:
        self.config = config

    def train(
        self,
        model: BaseModel[Any, Any],
        train_data: Any,
        val_data: Any = None,
    ) -> TrainingResult:
        """Execute a training run.

        Args:
            model: Model instance to train.
            train_data: Training data.
            val_data: Optional validation data.

        Returns:
            TrainingResult with metrics and model artifacts.
        """
        logger.info(
            "starting_training",
            model=self.config.model_name,
            experiment=self.config.experiment_name,
        )

        if self.config.log_to_mlflow:
            return self._train_with_mlflow(model, train_data, val_data)
        return self._train_simple(model, train_data, val_data)

    def _train_simple(
        self,
        model: BaseModel[Any, Any],
        train_data: Any,
        val_data: Any = None,
    ) -> TrainingResult:
        """Train without MLflow tracking."""
        metrics = model.train(train_data, val_data)
        return TrainingResult(metrics=metrics)

    def _train_with_mlflow(
        self,
        model: BaseModel[Any, Any],
        train_data: Any,
        val_data: Any = None,
    ) -> TrainingResult:
        """Train with MLflow experiment tracking."""
        import mlflow

        mlflow.set_experiment(self.config.experiment_name)

        with mlflow.start_run(
            run_name=self.config.model_name,
            tags=self.config.tags,
        ) as run:
            # Log hyperparameters
            mlflow.log_params(model.get_params())
            mlflow.log_params({"max_epochs": self.config.max_epochs})

            # Train
            metrics = model.train(train_data, val_data)

            # Log metrics
            mlflow.log_metrics(metrics)

            # Save model
            model_path = f"/tmp/hades_models/{run.info.run_id}"
            model.save(model_path)

            # Log model artifact
            mlflow.log_artifacts(model_path, "model")

            model_uri = f"runs:/{run.info.run_id}/model"

            logger.info(
                "training_complete",
                run_id=run.info.run_id,
                metrics=metrics,
            )

            return TrainingResult(
                metrics=metrics,
                model_path=model_path,
                run_id=run.info.run_id,
                model_uri=model_uri,
            )
