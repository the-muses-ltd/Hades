# Hades MLOps Pipeline

## Project Overview
End-to-end MLOps pipeline supporting multi-domain ML (NLP, CV, tabular) on GCP/GKE with Kubeflow Pipelines orchestration.

## Tech Stack
- **ML/Python**: Python 3.11+, PyTorch, scikit-learn, XGBoost
- **Orchestration**: Kubeflow Pipelines (KFP v2 SDK)
- **Experiment Tracking**: MLflow
- **Feature Store**: Feast
- **Data Validation**: Great Expectations
- **Data Versioning**: DVC (GCS remote)
- **Model Serving**: KServe
- **HP Tuning**: Katib
- **Monitoring**: Prometheus + Grafana + Evidently AI
- **Logging**: Grafana Loki
- **CI/CD**: GitHub Actions + ArgoCD
- **IaC**: Terraform (GCP) + Helm + Kustomize
- **Dashboard**: Next.js (TypeScript)
- **Local K8s**: kind + MinIO + PostgreSQL

## Commands
```bash
make lint          # Run ruff linter
make format        # Run black formatter
make typecheck     # Run mypy
make test          # Run unit tests
make test-int      # Run integration tests (requires local cluster)
make local-up      # Start local kind cluster + services
make local-down    # Tear down local environment
make local-test    # Run full E2E test on local cluster
make build         # Build all Docker images
```

## Directory Structure
- `src/hades/` — Core Python ML package
- `pipelines/` — Kubeflow Pipeline definitions
- `dashboard/` — Next.js TypeScript dashboard
- `infrastructure/` — Terraform, Helm, Kustomize
- `tests/` — Unit, integration, model validation tests
- `local/` — Local development environment (kind)
- `configs/` — Runtime configs per ML domain
- `feature_store/` — Feast feature definitions
- `data/` — DVC-tracked data directory

## Development
- Python package managed via `uv` (pyproject.toml in src/)
- Linting: ruff, Formatting: black, Type checking: mypy
- All Python code uses type hints
- Tests run with pytest
- Dashboard uses Next.js 15 with TypeScript strict mode
