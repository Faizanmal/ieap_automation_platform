#!/usr/bin/env bash
set -euo pipefail

# Shared-VPS production deploy script for IEAP backend (behind existing mycrm-caddy-1).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$BACKEND_DIR"

if [[ ! -f .env ]]; then
  echo "ERROR: backend/.env not found. Copy .env.production.example to .env and fill in secrets."
  exit 1
fi

set -a
source .env
set +a

COMPOSE="docker compose -f docker-compose.vps.yml"
LOCAL_PORT="${API_LOCAL_PORT:-8100}"

echo "==> Building updated backend images..."
$COMPOSE build api worker beat

echo "==> Ensuring PostgreSQL and Redis are running..."
$COMPOSE up -d postgres redis

echo "==> Running Alembic database migrations..."
$COMPOSE run --rm api python -m alembic upgrade head

echo "==> Starting IEAP API and Celery workers..."
$COMPOSE up -d --remove-orphans api worker beat

echo "==> Verifying local API health on 127.0.0.1:${LOCAL_PORT}..."
for i in {1..15}; do
  if curl -fsS "http://127.0.0.1:${LOCAL_PORT}/api/v1/health/ready" >/dev/null 2>&1; then
    echo "SUCCESS: Local API is ready on 127.0.0.1:${LOCAL_PORT}!"
    echo "Next: ensure ieap-api.faizanmalik.me block is in mycrm-caddy-1 Caddyfile and reload Caddy."
    exit 0
  fi
  sleep 2
done

echo "WARNING: Health check did not return 200 yet. Check logs with: $COMPOSE logs -f api"
exit 1
