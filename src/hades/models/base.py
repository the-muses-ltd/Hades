"""Abstract model interface for multi-domain ML."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Generic, Optional, TypeVar

import pandas as pd
import structlog

logger = structlog.get_logger(__name__)

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


class BaseModel(ABC, Generic[InputT, OutputT]):
    """Abstract base class for all ML models in Hades.

    Supports any ML domain (NLP, CV, tabular) through generic typing.
    Implementations must define train, predict, evaluate, save, and load.
    """

    def __init__(self, model_name: str, **hyperparams: Any) -> None:
        self.model_name = model_name
        self.hyperparams = hyperparams
        self._model: Any = None
        self._is_trained = False

    @property
    def is_trained(self) -> bool:
        return self._is_trained

    @abstractmethod
    def train(self, train_data: InputT, val_data: Optional[InputT] = None) -> dict[str, float]:
        """Train the model and return training metrics.

        Args:
            train_data: Training data (format depends on domain).
            val_data: Optional validation data.

        Returns:
            Dictionary of metric name -> value.
        """
        ...

    @abstractmethod
    def predict(self, data: InputT) -> OutputT:
        """Run inference on input data.

        Args:
            data: Input data for prediction.

        Returns:
            Model predictions.
        """
        ...

    @abstractmethod
    def evaluate(self, data: InputT, labels: Any) -> dict[str, float]:
        """Evaluate model performance.

        Args:
            data: Evaluation input data.
            labels: Ground truth labels.

        Returns:
            Dictionary of metric name -> value.
        """
        ...

    @abstractmethod
    def save(self, path: str) -> None:
        """Save model artifacts to a path.

        Args:
            path: Directory path to save model.
        """
        ...

    @abstractmethod
    def load(self, path: str) -> None:
        """Load model artifacts from a path.

        Args:
            path: Directory path to load model from.
        """
        ...

    def get_params(self) -> dict[str, Any]:
        """Return model hyperparameters."""
        return self.hyperparams.copy()


class TabularModel(BaseModel[pd.DataFrame, pd.Series]):
    """Base class for tabular ML models (sklearn-compatible)."""

    def __init__(
        self,
        model_name: str,
        target_column: str,
        feature_columns: Optional[list[str]] = None,
        **hyperparams: Any,
    ) -> None:
        super().__init__(model_name, **hyperparams)
        self.target_column = target_column
        self.feature_columns = feature_columns

    def _split_features_target(
        self, data: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.Series]:
        """Split DataFrame into features and target."""
        target = data[self.target_column]
        if self.feature_columns:
            features = data[self.feature_columns]
        else:
            features = data.drop(columns=[self.target_column])
        return features, target


class SklearnModel(TabularModel):
    """Wrapper for scikit-learn compatible models."""

    def __init__(
        self,
        model_name: str,
        model_class: type,
        target_column: str,
        feature_columns: Optional[list[str]] = None,
        **hyperparams: Any,
    ) -> None:
        super().__init__(model_name, target_column, feature_columns, **hyperparams)
        self._model = model_class(**hyperparams)

    def train(
        self, train_data: pd.DataFrame, val_data: Optional[pd.DataFrame] = None
    ) -> dict[str, float]:
        X_train, y_train = self._split_features_target(train_data)
        self._model.fit(X_train, y_train)
        self._is_trained = True

        metrics: dict[str, float] = {"train_score": self._model.score(X_train, y_train)}

        if val_data is not None:
            X_val, y_val = self._split_features_target(val_data)
            metrics["val_score"] = self._model.score(X_val, y_val)

        logger.info("model_trained", model=self.model_name, metrics=metrics)
        return metrics

    def predict(self, data: pd.DataFrame) -> pd.Series:
        if self.feature_columns:
            X = data[self.feature_columns]
        else:
            X = data.drop(columns=[self.target_column], errors="ignore")
        return pd.Series(self._model.predict(X))

    def evaluate(self, data: pd.DataFrame, labels: Any) -> dict[str, float]:
        if self.feature_columns:
            X = data[self.feature_columns]
        else:
            X = data
        return {"score": self._model.score(X, labels)}

    def save(self, path: str) -> None:
        import joblib

        save_path = Path(path)
        save_path.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._model, save_path / "model.joblib")
        logger.info("model_saved", path=path)

    def load(self, path: str) -> None:
        import joblib

        self._model = joblib.load(Path(path) / "model.joblib")
        self._is_trained = True
        logger.info("model_loaded", path=path)
