"""Pipeline helper utilities."""

import json
from typing import Any


def serialize_metrics(metrics: dict[str, float]) -> str:
    """Serialize metrics dict to JSON string for pipeline output."""
    return json.dumps(metrics)


def deserialize_metrics(metrics_json: str) -> dict[str, float]:
    """Deserialize metrics from JSON string."""
    return json.loads(metrics_json)


def format_model_uri(run_id: str, artifact_path: str = "model") -> str:
    """Format an MLflow model URI from run ID."""
    return f"runs:/{run_id}/{artifact_path}"


def format_registry_uri(model_name: str, stage: str = "Production") -> str:
    """Format an MLflow registry model URI."""
    return f"models:/{model_name}/{stage}"


def create_component_image_tag(
    component_name: str,
    registry: str = "gcr.io/hades-project",
    tag: str = "latest",
) -> str:
    """Create a Docker image tag for a pipeline component."""
    return f"{registry}/hades-{component_name}:{tag}"
