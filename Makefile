.PHONY: help lint format typecheck test test-int test-model local-up local-down local-test build clean

PYTHON := python
PYTEST := pytest
UV := uv

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ─── Development ───────────────────────────────────────────────

install: ## Install all dependencies
	cd src && $(UV) pip install -e ".[dev]"
	cd dashboard && npm install

lint: ## Run linter (ruff)
	cd src && $(UV) run ruff check hades/
	cd src && $(UV) run ruff check ../pipelines/
	cd src && $(UV) run ruff check ../tests/

format: ## Run formatter (black)
	cd src && $(UV) run black hades/ ../pipelines/ ../tests/

typecheck: ## Run type checker (mypy)
	cd src && $(UV) run mypy hades/

# ─── Testing ───────────────────────────────────────────────────

test: ## Run unit tests
	cd src && $(UV) run $(PYTEST) ../tests/unit/ -m unit

test-int: ## Run integration tests (requires local cluster)
	cd src && $(UV) run $(PYTEST) ../tests/integration/ -m integration

test-model: ## Run model validation tests
	cd src && $(UV) run $(PYTEST) ../tests/model_validation/ -m model_validation

test-all: ## Run all tests
	cd src && $(UV) run $(PYTEST) ../tests/

# ─── Local Environment ────────────────────────────────────────

local-up: ## Start all local services (docker compose)
	docker compose -f docker-compose.local.yml up -d
	@echo ""
	@echo "=========================================="
	@echo " Services Available"
	@echo "=========================================="
	@echo " MinIO Console:    http://localhost:9001  (minioadmin/minioadmin)"
	@echo " MinIO API:        http://localhost:9000"
	@echo " MLflow UI:        http://localhost:5000"
	@echo " PostgreSQL:       localhost:5432         (hades/hades)"
	@echo " Redis:            localhost:6379"
	@echo " Prometheus:       http://localhost:9090"
	@echo " Grafana:          http://localhost:3000  (admin/admin)"
	@echo "=========================================="

local-down: ## Tear down local environment
	docker compose -f docker-compose.local.yml down -v

local-test: test ## Run full E2E test on local cluster
	cd src && $(UV) run $(PYTEST) ../tests/integration/ -m integration -v
	@echo "✓ Local E2E tests passed"

# ─── Docker ────────────────────────────────────────────────────

build: ## Build all Docker images
	docker build -t hades-ml:latest -f src/Dockerfile src/
	docker build -t hades-dashboard:latest -f dashboard/Dockerfile dashboard/

build-components: ## Build pipeline component images
	@for dir in pipelines/components/*/; do \
		name=$$(basename $$dir); \
		if [ -f "$$dir/Dockerfile" ]; then \
			echo "Building $$name..."; \
			docker build -t hades-$$name:latest -f $$dir/Dockerfile .; \
		fi; \
	done

# ─── Infrastructure ───────────────────────────────────────────

tf-init: ## Initialize Terraform
	cd infrastructure/terraform && terraform init

tf-plan: ## Plan Terraform changes
	cd infrastructure/terraform && terraform plan

tf-apply: ## Apply Terraform changes
	cd infrastructure/terraform && terraform apply

# ─── Dashboard ─────────────────────────────────────────────────

dashboard-dev: ## Start dashboard in development mode
	cd dashboard && npm run dev

dashboard-build: ## Build dashboard for production
	cd dashboard && npm run build

# ─── Utilities ─────────────────────────────────────────────────

clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .next -exec rm -rf {} + 2>/dev/null || true
	rm -rf src/dist src/build src/*.egg-info
