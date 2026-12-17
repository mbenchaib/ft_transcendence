#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-ft_transcendence}"

COMPOSE=(
    docker compose
    --env-file .env
    -f compose.yaml
)

echo "[1/9] Validating prerequisites..."

for command in docker python3 openssl; do
    command -v "$command" >/dev/null || {
        echo "ERROR: Missing command: $command" >&2
        exit 1
    }
done

if [[ ! -f .env ]]; then
    echo "ERROR: Missing .env. Create it from .env.example." >&2
    exit 1
fi

if grep -Eq '=CHANGE_ME[[:space:]]*$' .env; then
    echo "ERROR: Replace placeholder credentials in .env." >&2
    exit 1
fi

docker compose version

BOOTSTRAP_DIR="$(mktemp -d)"
trap 'rmdir "$BOOTSTRAP_DIR"' EXIT

export NGINX_DOCKER_LOG_DIR="$BOOTSTRAP_DIR"
export BACKEND_DOCKER_LOG_DIR="$BOOTSTRAP_DIR"

"${COMPOSE[@]}" config --quiet

echo "[2/9] Initializing TLS certificates..."

bash observability/scripts/generate-nginx-tls.sh
bash observability/scripts/generate-logstash-tls.sh

echo "[3/9] Building application images..."

"${COMPOSE[@]}" build backend frontend

echo "[4/9] Starting PostgreSQL and running migrations..."

"${COMPOSE[@]}" up -d --wait \
    --wait-timeout 120 postgres

"${COMPOSE[@]}" run --rm --no-deps backend \
    python manage.py migrate --noinput

echo "[5/9] Starting application services..."

"${COMPOSE[@]}" up -d --wait \
    --wait-timeout 180 postgres backend frontend nginx

echo "[6/9] Refreshing Docker log paths..."

python3 observability/scripts/refresh-log-paths.py

unset NGINX_DOCKER_LOG_DIR BACKEND_DOCKER_LOG_DIR

"${COMPOSE[@]}" config --quiet

echo "[7/9] Starting Elasticsearch..."

"${COMPOSE[@]}" up -d --wait \
    --wait-timeout 420 elasticsearch

echo "[8/9] Configuring Elasticsearch, archiving and retention..."

bash observability/scripts/sync-elasticsearch-ca.sh
bash observability/scripts/configure-logstash-user.sh

bash observability/scripts/configure-snapshot-repository.sh
bash observability/scripts/configure-log-archive.sh
bash observability/scripts/configure-log-retention.sh

bash observability/scripts/apply-index-template.sh

echo "[9/9] Starting complete infrastructure..."

"${COMPOSE[@]}" up -d --wait \
    --wait-timeout 420

"${COMPOSE[@]}" ps -a

echo "DEPLOYMENT=PASS"
