"""KServe model serving wrapper."""

from typing import Any, Optional

import structlog

from hades.config.settings import KServeSettings, get_settings

logger = structlog.get_logger(__name__)


class ModelServer:
    """Manages model deployment to KServe."""

    def __init__(self, settings: Optional[KServeSettings] = None) -> None:
        self.settings = settings or get_settings().kserve

    def deploy(
        self,
        model_name: str,
        model_uri: str,
        model_format: Optional[str] = None,
        namespace: Optional[str] = None,
        canary_traffic_percent: int = 0,
        min_replicas: int = 1,
        max_replicas: int = 3,
    ) -> dict[str, Any]:
        """Deploy a model to KServe as an InferenceService.

        Args:
            model_name: Name of the inference service.
            model_uri: URI pointing to model artifacts (GCS, S3, etc.).
            model_format: Model format (sklearn, xgboost, pytorch, tensorflow, mlflow).
            namespace: K8s namespace (uses default from settings if not provided).
            canary_traffic_percent: Percentage of traffic for canary deployment (0 = no canary).
            min_replicas: Minimum number of replicas.
            max_replicas: Maximum number of replicas.

        Returns:
            InferenceService spec as dict.
        """
        ns = namespace or self.settings.namespace
        fmt = model_format or self.settings.default_model_format

        inference_service = {
            "apiVersion": "serving.kserve.io/v1beta1",
            "kind": "InferenceService",
            "metadata": {
                "name": model_name,
                "namespace": ns,
                "annotations": {
                    "serving.kserve.io/autoscalerClass": "hpa",
                    "serving.kserve.io/minReplicas": str(min_replicas),
                    "serving.kserve.io/maxReplicas": str(max_replicas),
                },
            },
            "spec": {
                "predictor": {
                    "model": {
                        "modelFormat": {"name": fmt},
                        "storageUri": model_uri,
                    },
                },
            },
        }

        if canary_traffic_percent > 0:
            inference_service["spec"]["predictor"]["canaryTrafficPercent"] = (
                canary_traffic_percent
            )

        logger.info(
            "deploying_model",
            name=model_name,
            namespace=ns,
            format=fmt,
            canary_percent=canary_traffic_percent,
        )

        return self._apply_inference_service(inference_service)

    def _apply_inference_service(self, spec: dict[str, Any]) -> dict[str, Any]:
        """Apply an InferenceService to Kubernetes."""
        try:
            from kubernetes import client, config

            try:
                config.load_incluster_config()
            except config.ConfigException:
                config.load_kube_config()

            api = client.CustomObjectsApi()
            name = spec["metadata"]["name"]
            namespace = spec["metadata"]["namespace"]

            try:
                api.get_namespaced_custom_object(
                    group="serving.kserve.io",
                    version="v1beta1",
                    namespace=namespace,
                    plural="inferenceservices",
                    name=name,
                )
                # Update existing
                result = api.patch_namespaced_custom_object(
                    group="serving.kserve.io",
                    version="v1beta1",
                    namespace=namespace,
                    plural="inferenceservices",
                    name=name,
                    body=spec,
                )
                logger.info("inference_service_updated", name=name)
            except client.ApiException as e:
                if e.status == 404:
                    # Create new
                    result = api.create_namespaced_custom_object(
                        group="serving.kserve.io",
                        version="v1beta1",
                        namespace=namespace,
                        plural="inferenceservices",
                        body=spec,
                    )
                    logger.info("inference_service_created", name=name)
                else:
                    raise

            return result  # type: ignore[no-any-return]

        except ImportError:
            logger.warning("kubernetes_client_not_available, returning spec only")
            return spec

    def get_inference_url(
        self, model_name: str, namespace: Optional[str] = None
    ) -> Optional[str]:
        """Get the inference URL for a deployed model."""
        ns = namespace or self.settings.namespace

        if self.settings.ingress_host:
            return (
                f"http://{self.settings.ingress_host}/v1/models/{model_name}:predict"
            )
        return f"http://{model_name}.{ns}.svc.cluster.local/v1/models/{model_name}:predict"

    def rollback(
        self, model_name: str, namespace: Optional[str] = None
    ) -> None:
        """Rollback a canary deployment by setting canary traffic to 0."""
        logger.info("rolling_back_canary", model=model_name)
        self.deploy(
            model_name=model_name,
            model_uri="",  # Keep existing model
            namespace=namespace,
            canary_traffic_percent=0,
        )
