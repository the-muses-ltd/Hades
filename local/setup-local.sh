#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CLUSTER_NAME="hades-local"

echo "=========================================="
echo " Hades Local Environment Setup"
echo "=========================================="

# ── Check prerequisites ─────────────────────────────────────
check_command() {
    if ! command -v "$1" &>/dev/null; then
        echo "ERROR: $1 is required but not installed."
        exit 1
    fi
}

check_command docker
check_command kind
check_command kubectl
check_command helm

echo "[1/7] Checking prerequisites... OK"

# ── Create kind cluster ──────────────────────────────────────
if kind get clusters 2>/dev/null | grep -q "$CLUSTER_NAME"; then
    echo "[2/7] Kind cluster '$CLUSTER_NAME' already exists, skipping creation"
else
    echo "[2/7] Creating kind cluster '$CLUSTER_NAME'..."
    kind create cluster --config "$SCRIPT_DIR/kind-config.yaml"
fi

kubectl cluster-info --context "kind-$CLUSTER_NAME"

# ── Start supporting services via docker-compose ─────────────
echo "[3/7] Starting supporting services (MinIO, PostgreSQL, Redis, MLflow)..."
docker compose -f "$PROJECT_ROOT/docker-compose.local.yml" up -d

echo "Waiting for services to be healthy..."
sleep 10

# ── Add Helm repositories ────────────────────────────────────
echo "[4/7] Adding Helm repositories..."
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts 2>/dev/null || true
helm repo add grafana https://grafana.github.io/helm-charts 2>/dev/null || true
helm repo update

# ── Install monitoring stack ─────────────────────────────────
echo "[5/7] Installing monitoring stack (Prometheus + Grafana)..."
helm upgrade --install prometheus prometheus-community/kube-prometheus-stack \
    --namespace monitoring \
    --create-namespace \
    --set grafana.enabled=true \
    --set grafana.service.type=NodePort \
    --set grafana.service.nodePort=30000 \
    --set alertmanager.enabled=true \
    --set prometheus.prometheusSpec.retention=7d \
    --wait --timeout 5m || echo "WARNING: Monitoring stack install failed (non-critical for local dev)"

# ── Install NGINX Ingress ────────────────────────────────────
echo "[6/7] Installing NGINX Ingress Controller..."
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml 2>/dev/null || true
kubectl wait --namespace ingress-nginx \
    --for=condition=ready pod \
    --selector=app.kubernetes.io/component=controller \
    --timeout=120s 2>/dev/null || echo "WARNING: Ingress controller not ready yet"

# ── Summary ──────────────────────────────────────────────────
echo "[7/7] Setup complete!"
echo ""
echo "=========================================="
echo " Services Available"
echo "=========================================="
echo " MinIO Console:    http://localhost:9001  (minioadmin/minioadmin)"
echo " MinIO API:        http://localhost:9000"
echo " MLflow UI:        http://localhost:5000"
echo " PostgreSQL:       localhost:5432         (hades/hades)"
echo " Redis:            localhost:6379"
echo " Grafana:          http://localhost:30000 (admin/prom-operator)"
echo " Kubernetes:       kubectl --context kind-$CLUSTER_NAME"
echo "=========================================="
echo ""
echo "Run 'make test' to execute unit tests"
echo "Run 'make local-test' to run full E2E pipeline"
