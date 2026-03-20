"""Pipeline configuration utilities."""

from dataclasses import dataclass, field
from typing import Any

import yaml


@dataclass
class PipelineConfig:
    """Configuration for a Kubeflow Pipeline run."""

    pipeline_name: str
    model_name: str
    experiment_name: str
    data_source: str
    target_column: str
    feature_columns: list[str] = field(default_factory=list)
    model_type: str = "sklearn"
    hyperparams: dict[str, Any] = field(default_factory=dict)
    training_config: dict[str, Any] = field(default_factory=dict)
    serving_config: dict[str, Any] = field(default_factory=dict)
    validation_expectations: list[dict[str, Any]] = field(default_factory=list)


def load_pipeline_config(config_path: str) -> PipelineConfig:
    """Load pipeline configuration from a YAML file."""
    with open(config_path) as f:
        raw = yaml.safe_load(f)
    return PipelineConfig(**raw)
