"""Application settings with environment-based configuration."""

from enum import Enum
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Environment(str, Enum):
    LOCAL = "local"
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"


class StorageSettings(BaseSettings):
    """Object storage configuration (GCS in prod, MinIO locally)."""

    endpoint_url: Optional[str] = Field(
        default=None,
        description="S3-compatible endpoint URL (set for MinIO, None for GCS)",
    )
    bucket_artifacts: str = Field(default="hades-mlflow-artifacts")
    bucket_data: str = Field(default="hades-dvc-data")
    bucket_models: str = Field(default="hades-models")
    bucket_feast_registry: str = Field(default="hades-feast-registry")
    access_key: Optional[str] = None
    secret_key: Optional[str] = None


class MLflowSettings(BaseSettings):
    """MLflow tracking server configuration."""

    tracking_uri: str = Field(default="http://localhost:5000")
    registry_uri: Optional[str] = Field(default=None)
    experiment_name: str = Field(default="default")


class FeastSettings(BaseSettings):
    """Feast feature store configuration."""

    repo_path: str = Field(default="feature_store/")
    online_store_type: str = Field(default="redis")
    online_store_host: str = Field(default="localhost")
    online_store_port: int = Field(default=6379)
    offline_store_type: str = Field(default="file")


class KServeSettings(BaseSettings):
    """KServe model serving configuration."""

    namespace: str = Field(default="default")
    ingress_host: Optional[str] = None
    default_model_format: str = Field(default="mlflow")


class MonitoringSettings(BaseSettings):
    """Monitoring and observability configuration."""

    prometheus_url: str = Field(default="http://localhost:9090")
    grafana_url: str = Field(default="http://localhost:3000")
    drift_check_interval_minutes: int = Field(default=60)
    drift_threshold_psi: float = Field(default=0.2)
    drift_threshold_accuracy_drop: float = Field(default=0.05)
    enable_auto_retrain: bool = Field(default=True)


class Settings(BaseSettings):
    """Root application settings."""

    model_config = {"env_prefix": "HADES_", "env_nested_delimiter": "__"}

    environment: Environment = Field(default=Environment.LOCAL)
    project_name: str = Field(default="hades")
    log_level: str = Field(default="INFO")

    storage: StorageSettings = Field(default_factory=StorageSettings)
    mlflow: MLflowSettings = Field(default_factory=MLflowSettings)
    feast: FeastSettings = Field(default_factory=FeastSettings)
    kserve: KServeSettings = Field(default_factory=KServeSettings)
    monitoring: MonitoringSettings = Field(default_factory=MonitoringSettings)

    @property
    def is_local(self) -> bool:
        return self.environment == Environment.LOCAL

    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PROD


def get_settings() -> Settings:
    """Load settings from environment variables."""
    return Settings()
