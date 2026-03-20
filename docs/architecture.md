# Architecture Decision Records

## ADR-001: Kubeflow Pipelines for Orchestration

**Status**: Accepted

**Context**: Need a pipeline orchestrator for ML workflows on Kubernetes.

**Decision**: Use Kubeflow Pipelines v2 SDK with KFP components.

**Rationale**: Native K8s integration, strong ML focus, includes Katib for HP tuning, Apache 2.0 license.

---

## ADR-002: MLflow for Experiment Tracking

**Status**: Accepted

**Context**: Need experiment tracking and model registry.

**Decision**: Use MLflow with PostgreSQL backend and GCS/MinIO artifact store.

**Rationale**: Industry standard, supports all ML frameworks, Apache 2.0 license, strong model registry.

---

## ADR-003: KServe for Model Serving

**Status**: Accepted

**Context**: Need production model serving with A/B testing.

**Decision**: Use KServe with Istio for traffic management.

**Rationale**: Supports canary/A/B deployments natively, autoscaling, multi-framework support, Apache 2.0 license.

---

## ADR-004: Evidently AI for Drift Detection

**Status**: Accepted

**Context**: Need automated data and model drift detection.

**Decision**: Use Evidently AI with PSI-based drift detection and Kubeflow recurring pipelines.

**Rationale**: Rich reporting, supports multiple drift metrics, Apache 2.0 license, integrates with ML pipelines.

---

## ADR-005: Local Development with kind

**Status**: Accepted

**Context**: Need full E2E testing locally without cloud dependencies.

**Decision**: Use kind (Kubernetes in Docker) with MinIO (S3-compat), PostgreSQL, and Redis.

**Rationale**: Mirrors production topology, no cloud costs for development, fast iteration.
