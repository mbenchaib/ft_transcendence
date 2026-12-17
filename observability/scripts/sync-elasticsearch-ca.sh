#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

CERT_DIR="observability/logstash/certs"
CA_FILE="$CERT_DIR/ca.crt"

mkdir -p "$CERT_DIR"

TMP_FILE="$(mktemp "$CERT_DIR/.ca.crt.XXXXXX")"
trap 'rm -f "$TMP_FILE"' EXIT

echo "Extracting Elasticsearch public CA..."

docker compose exec -T elasticsearch \
    cat /usr/share/elasticsearch/config/certs/ca/ca.crt \
    > "$TMP_FILE"

echo "Validating Elasticsearch CA..."

openssl x509 -in "$TMP_FILE" -noout -checkend 0

if [[ -e "$CA_FILE" && ! -f "$CA_FILE" ]]; then
    echo "ERROR: CA destination is not a regular file." >&2
    exit 1
fi

if [[ -f "$CA_FILE" ]] && cmp -s "$TMP_FILE" "$CA_FILE"; then
    echo "Elasticsearch CA already synchronized."
else
    chmod 644 "$TMP_FILE"
    mv "$TMP_FILE" "$CA_FILE"
    echo "Elasticsearch CA synchronized."
fi

chmod 644 "$CA_FILE"

echo "ELASTICSEARCH_CA_SYNC=PASS"
