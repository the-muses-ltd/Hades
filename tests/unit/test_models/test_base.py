"""Tests for base model classes."""

import pandas as pd
import pytest

from hades.models.base import SklearnModel


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "f1": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
        "f2": [10, 20, 30, 40, 50, 60, 70, 80],
        "target": [0, 1, 0, 1, 0, 1, 0, 1],
    })


class TestSklearnModel:
    def test_train(self, sample_data):
        from sklearn.ensemble import RandomForestClassifier
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=10,
            random_state=42,
        )
        metrics = model.train(sample_data)
        assert "train_score" in metrics
        assert model.is_trained is True

    def test_train_with_validation(self, sample_data):
        from sklearn.ensemble import RandomForestClassifier
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=10,
            random_state=42,
        )
        train = sample_data.iloc[:6]
        val = sample_data.iloc[6:]
        metrics = model.train(train, val)
        assert "val_score" in metrics

    def test_predict(self, sample_data):
        from sklearn.ensemble import RandomForestClassifier
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=10,
            random_state=42,
        )
        model.train(sample_data)
        predictions = model.predict(sample_data)
        assert len(predictions) == len(sample_data)

    def test_save_load(self, sample_data, tmp_path):
        from sklearn.ensemble import RandomForestClassifier
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=10,
            random_state=42,
        )
        model.train(sample_data)
        model.save(str(tmp_path))

        model2 = SklearnModel(
            model_name="test-rf-loaded",
            model_class=RandomForestClassifier,
            target_column="target",
        )
        model2.load(str(tmp_path))
        assert model2.is_trained is True

    def test_get_params(self):
        from sklearn.ensemble import RandomForestClassifier
        model = SklearnModel(
            model_name="test-rf",
            model_class=RandomForestClassifier,
            target_column="target",
            n_estimators=50,
        )
        params = model.get_params()
        assert params["n_estimators"] == 50
