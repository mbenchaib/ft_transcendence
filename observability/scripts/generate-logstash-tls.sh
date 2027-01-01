#!/usr/bin/env bash
set -euo pipefail
umask 077

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

TLS_DIR="observability/tls"
KEY_FILE="$TLS_DIR/logstash.pkcs8.key"

mkdir -p "$TLS_DIR"

if [ -d "$KEY_FILE" ]; then
    rmdir "$KEY_FILE"
fi

# Protect the private key from Git
if git ls-files --error-unmatch "$KEY_FILE" >/dev/null 2>&1; then
    echo "ERROR: Private key is tracked by Git."
    exit 1
fi

if ! git check-ignore -q "$KEY_FILE"; then
    printf '\n/observability/tls/logstash.pkcs8.key\n' >> .gitignore
fi
CA_FILE="$TLS_DIR/ca.crt"
CERT_FILE="$TLS_DIR/logstash.crt"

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

if [[ -e "$CA_FILE" || -e "$CERT_FILE" || -e "$KEY_FILE" ]]; then
    echo "Incomplete Logstash TLS files - regenerating all three files."
    rm -f "$CA_FILE" "$CERT_FILE" "$KEY_FILE"
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

echo "[1/5] Generating CA..."

openssl req -x509 -newkey rsa:3072 -nodes \
    -keyout "$WORK_DIR/ca.key" \
    -out "$WORK_DIR/ca.crt" \
    -days 3650 \
    -sha256 \
    -subj "/CN=ft_transcendence-logstash-CA" \
    -addext "basicConstraints=critical,CA:TRUE" \
    -addext "keyUsage=critical,keyCertSign,cRLSign"

echo "[2/5] Generating Logstash key..."

openssl req -new -newkey rsa:2048 -nodes \
    -keyout "$WORK_DIR/logstash.key" \
    -out "$WORK_DIR/logstash.csr" \
    -subj "/CN=logstash"

echo "[3/5] Signing Logstash certificate..."

cat > "$WORK_DIR/logstash.ext" <<EXT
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

echo "[4/5] Converting key to PKCS#8..."

openssl pkcs8 -topk8 -nocrypt \
    -in "$WORK_DIR/logstash.key" \
    -out "$WORK_DIR/logstash.pkcs8.key"

echo "[5/5] Validating and installing certificates..."

openssl verify \
    -CAfile "$WORK_DIR/ca.crt" \
    -verify_hostname logstash \
    "$WORK_DIR/logstash.crt"

openssl pkey \
    -in "$WORK_DIR/logstash.pkcs8.key" \
    -noout -check

install -m 644 "$WORK_DIR/ca.crt" "$TLS_DIR/ca.crt"
install -m 644 "$WORK_DIR/logstash.crt" "$TLS_DIR/logstash.crt"
install -m 640 "$WORK_DIR/logstash.pkcs8.key" "$KEY_FILE"

echo "TLS_GENERATION=PASS"
