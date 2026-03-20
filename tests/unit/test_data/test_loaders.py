"""Tests for data loaders."""

import tempfile
from pathlib import Path

import pandas as pd
import pytest

from hades.data.loaders import FileDataLoader, get_data_loader


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "feature1": [1.0, 2.0, 3.0, 4.0],
        "feature2": [10, 20, 30, 40],
        "target": [0, 1, 0, 1],
    })


class TestFileDataLoader:
    def test_load_csv(self, sample_df, tmp_path):
        path = tmp_path / "test.csv"
        sample_df.to_csv(path, index=False)

        loader = FileDataLoader()
        result = loader.load(str(path))
        assert len(result) == 4
        assert list(result.columns) == ["feature1", "feature2", "target"]

    def test_load_parquet(self, sample_df, tmp_path):
        path = tmp_path / "test.parquet"
        sample_df.to_parquet(path, index=False)

        loader = FileDataLoader()
        result = loader.load(str(path))
        assert len(result) == 4

    def test_save_csv(self, sample_df, tmp_path):
        path = tmp_path / "output.csv"
        loader = FileDataLoader()
        loader.save(sample_df, str(path))
        assert path.exists()

    def test_unsupported_format(self):
        loader = FileDataLoader()
        with pytest.raises(ValueError, match="Unsupported file format"):
            loader.load("test.xyz")

    def test_validate_source_exists(self, sample_df, tmp_path):
        path = tmp_path / "test.csv"
        sample_df.to_csv(path, index=False)
        loader = FileDataLoader()
        assert loader.validate_source(str(path)) is True

    def test_validate_source_not_exists(self):
        loader = FileDataLoader()
        assert loader.validate_source("/nonexistent/file.csv") is False


class TestGetDataLoader:
    def test_returns_file_loader_for_local_path(self):
        loader = get_data_loader("/path/to/file.csv")
        assert isinstance(loader, FileDataLoader)

    def test_returns_gcs_loader_for_gs_path(self):
        from hades.data.loaders import GCSDataLoader
        loader = get_data_loader("gs://bucket/file.csv")
        assert isinstance(loader, GCSDataLoader)
