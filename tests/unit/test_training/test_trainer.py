"""Tests for the training module."""

import pandas as pd
import pytest

from hades.training.trainer import TrainingConfig, Trainer


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "f1": range(100),
        "f2": range(100, 200),
        "target": [i % 2 for i in range(100)],
    })


class TestTrainer:
    def test_train_without_mlflow(self, sample_data):
        from sklearn.ensemble import RandomForestClassifier
        from hades.models.base import SklearnModel

        config = TrainingConfig(
            model_name="test-model",
            experiment_name="test-exp",
            log_to_mlflow=False,
        )
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=10,
            random_state=42,
        )
        trainer = Trainer(config)
        result = trainer.train(model, sample_data)
        assert result.metrics is not None
        assert "train_score" in result.metrics
