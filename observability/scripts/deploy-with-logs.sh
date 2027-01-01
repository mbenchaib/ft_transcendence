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
#!/usr/bin/env bash
set -euo pipefail
umask 077

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

TLS_DIR="observability/tls"
CA_FILE="$TLS_DIR/ca.crt"
CERT_FILE="$TLS_DIR/logstash.crt"
KEY_FILE="$TLS_DIR/logstash.pkcs8.key"

mkdir -p "$TLS_DIR"

# ---------------------------------------------------------------------------
# [1/6] Validate existing paths: fail loudly if anything is not a regular file
# ---------------------------------------------------------------------------
for f in "$CA_FILE" "$CERT_FILE" "$KEY_FILE"; do
    if [[ -e "$f" && ! -f "$f" ]]; then
        echo "ERROR: $f exists but is not a regular file." >&2
        echo "       Inspect it with: ls -la '$f' && file '$f'" >&2
        echo "       Remove it manually (e.g. rm -rf '$f') and re-run." >&2
        exit 1
    fi
done

# Protect the private key from Git
if git ls-files --error-unmatch "$KEY_FILE" >/dev/null 2>&1; then
    echo "ERROR: Private key is tracked by Git." >&2
    exit 1
fi

if ! git check-ignore -q "$KEY_FILE"; then
    printf '\n/observability/tls/logstash.pkcs8.key\n' >> .gitignore
fi

# ---------------------------------------------------------------------------
# [2/6] If a complete, valid set already exists, verify and reuse it
# ---------------------------------------------------------------------------
if [[ -f "$CA_FILE" && -f "$CERT_FILE" && -f "$KEY_FILE" ]]; then
    echo "Existing Logstash TLS certificates found."

    openssl verify \
        -CAfile "$CA_FILE" \
        -verify_hostname logstash \
        "$CERT_FILE"

    CERT_PUB="$(openssl x509 -in "$CERT_FILE" -pubkey -noout)"
    KEY_PUB="$(openssl pkey -in "$KEY_FILE" -pubout)"

    if [[ "$CERT_PUB" != "$KEY_PUB" ]]; then
        echo "ERROR: Logstash certificate and key do not match." >&2
        exit 1
    fi

    chmod 644 "$CA_FILE" "$CERT_FILE"
    chmod 640 "$KEY_FILE"

    echo "TLS_GENERATION=PASS"
    exit 0
fi

# ---------------------------------------------------------------------------
# [3/6] Otherwise regenerate the full set from scratch
# ---------------------------------------------------------------------------
echo "Incomplete or missing Logstash TLS set - regenerating all three files."
rm -f "$CA_FILE" "$CERT_FILE" "$KEY_FILE"

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

echo "[3/6] Generating CA..."

openssl req -x509 -newkey rsa:3072 -nodes \
    -keyout "$WORK_DIR/ca.key" \
    -out "$WORK_DIR/ca.crt" \
    -days 3650 \
    -sha256 \
    -subj "/CN=ft_transcendence-logstash-CA" \
    -addext "basicConstraints=critical,CA:TRUE" \
    -addext "keyUsage=critical,keyCertSign,cRLSign"

echo "[4/6] Generating Logstash key and certificate..."

openssl req -new -newkey rsa:2048 -nodes \
    -keyout "$WORK_DIR/logstash.key" \
    -out "$WORK_DIR/logstash.csr" \
    -subj "/CN=logstash"

cat > "$WORK_DIR/logstash.ext" <<'EXT'
basicConstraints=CA:FALSE
keyUsage=digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=DNS:logstash
EXT

openssl x509 -req \
    -in "$WORK_DIR/logstash.csr" \
    -CA "$WORK_DIR/ca.crt" \
    -CAkey "$WORK_DIR/ca.key" \
    -CAcreateserial \
    -out "$WORK_DIR/logstash.crt" \
    -days 365 \
    -sha256 \
    -extfile "$WORK_DIR/logstash.ext"

echo "[5/6] Converting key to PKCS#8 and validating..."

openssl pkcs8 -topk8 -nocrypt \
    -in "$WORK_DIR/logstash.key" \
    -out "$WORK_DIR/logstash.pkcs8.key"

openssl verify \
    -CAfile "$WORK_DIR/ca.crt" \
    -verify_hostname logstash \
    "$WORK_DIR/logstash.crt"

openssl pkey \
    -in "$WORK_DIR/logstash.pkcs8.key" \
    -noout -check

echo "[6/6] Installing certificates..."

install -m 644 "$WORK_DIR/ca.crt" "$CA_FILE"
install -m 644 "$WORK_DIR/logstash.crt" "$CERT_FILE"
install -m 640 "$WORK_DIR/logstash.pkcs8.key" "$KEY_FILE"

echo "TLS_GENERATION=PASS"
"${COMPOSE[@]}" ps -a

echo "DEPLOYMENT=PASS"
