"""Abstract data loading interface for multi-domain ML."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Optional

import pandas as pd


class DataLoader(ABC):
    """Abstract base class for data loading across ML domains."""

    @abstractmethod
    def load(self, source: str, **kwargs: Any) -> pd.DataFrame:
        """Load data from a source into a DataFrame."""
        ...

    @abstractmethod
    def save(self, data: pd.DataFrame, destination: str, **kwargs: Any) -> None:
        """Save data to a destination."""
        ...

    def validate_source(self, source: str) -> bool:
        """Check if a data source exists and is accessible."""
        return True


class FileDataLoader(DataLoader):
    """Load data from local or cloud file paths."""

    SUPPORTED_FORMATS = {".csv", ".parquet", ".json", ".jsonl", ".feather"}

    def load(self, source: str, **kwargs: Any) -> pd.DataFrame:
        path = Path(source)
        suffix = path.suffix.lower()

        if suffix == ".csv":
            return pd.read_csv(source, **kwargs)
        elif suffix == ".parquet":
            return pd.read_parquet(source, **kwargs)
        elif suffix == ".json":
            return pd.read_json(source, **kwargs)
        elif suffix == ".jsonl":
            return pd.read_json(source, lines=True, **kwargs)
        elif suffix == ".feather":
            return pd.read_feather(source, **kwargs)
        else:
            raise ValueError(
                f"Unsupported file format: {suffix}. "
                f"Supported: {self.SUPPORTED_FORMATS}"
            )

    def save(self, data: pd.DataFrame, destination: str, **kwargs: Any) -> None:
        path = Path(destination)
        suffix = path.suffix.lower()
        path.parent.mkdir(parents=True, exist_ok=True)

        if suffix == ".csv":
            data.to_csv(destination, index=False, **kwargs)
        elif suffix == ".parquet":
            data.to_parquet(destination, index=False, **kwargs)
        elif suffix == ".json":
            data.to_json(destination, **kwargs)
        elif suffix == ".feather":
            data.to_feather(destination, **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def validate_source(self, source: str) -> bool:
        return Path(source).exists()


class GCSDataLoader(DataLoader):
    """Load data from Google Cloud Storage."""

    def __init__(self, project: Optional[str] = None) -> None:
        self.project = project

    def load(self, source: str, **kwargs: Any) -> pd.DataFrame:
        if source.endswith(".parquet"):
            return pd.read_parquet(source, **kwargs)
        elif source.endswith(".csv"):
            return pd.read_csv(source, **kwargs)
        elif source.endswith(".json"):
            return pd.read_json(source, **kwargs)
        else:
            raise ValueError(f"Cannot infer format from GCS path: {source}")

    def save(self, data: pd.DataFrame, destination: str, **kwargs: Any) -> None:
        if destination.endswith(".parquet"):
            data.to_parquet(destination, index=False, **kwargs)
        elif destination.endswith(".csv"):
            data.to_csv(destination, index=False, **kwargs)
        else:
            raise ValueError(f"Cannot infer format from GCS path: {destination}")


def get_data_loader(source: str, **kwargs: Any) -> DataLoader:
    """Factory function to get the appropriate data loader."""
    if source.startswith("gs://"):
        return GCSDataLoader(**kwargs)
    return FileDataLoader()
