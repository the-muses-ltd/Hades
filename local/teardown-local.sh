#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CLUSTER_NAME="hades-local"

echo "=========================================="
echo " Hades Local Environment Teardown"
echo "=========================================="

# ── Delete kind cluster ──────────────────────────────────────
if kind get clusters 2>/dev/null | grep -q "$CLUSTER_NAME"; then
    echo "[1/2] Deleting kind cluster '$CLUSTER_NAME'..."
    kind delete cluster --name "$CLUSTER_NAME"
else
    echo "[1/2] Kind cluster '$CLUSTER_NAME' not found, skipping"
fi

# ── Stop docker-compose services ─────────────────────────────
echo "[2/2] Stopping docker-compose services..."
docker compose -f "$PROJECT_ROOT/docker-compose.local.yml" down -v

echo ""
echo "Local environment torn down successfully."
