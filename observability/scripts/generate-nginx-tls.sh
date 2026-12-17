#!/usr/bin/env bash
set -euo pipefail
umask 077

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

TLS_DIR="$PROJECT_ROOT/nginx/certs"
CERT="$TLS_DIR/nginx.crt"
KEY="$TLS_DIR/nginx.key"

mkdir -p "$TLS_DIR"

if [[ -e "$CERT" || -e "$KEY" ]]; then
    if [[ ! -f "$CERT" || ! -f "$KEY" ]]; then
        echo "ERROR: Incomplete TLS certificate pair." >&2
        exit 1
    fi

    echo "Existing Nginx TLS certificates found."
else
    echo "Generating Nginx TLS certificates..."

    openssl req -x509 \
        -nodes \
        -days 365 \
        -newkey rsa:2048 \
        -sha256 \
        -keyout "$KEY" \
        -out "$CERT" \
        -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,DNS:nginx,IP:127.0.0.1"
fi

chmod 600 "$KEY"
chmod 644 "$CERT"

echo "Validating certificate..."

openssl verify \
    -CAfile "$CERT" \
    -verify_hostname localhost \
    "$CERT"

openssl verify \
    -CAfile "$CERT" \
    -verify_hostname nginx \
    "$CERT"

openssl verify \
    -CAfile "$CERT" \
    -verify_ip 127.0.0.1 \
    "$CERT"

CERT_PUB="$(openssl x509 -in "$CERT" -pubkey -noout)"
KEY_PUB="$(openssl pkey -in "$KEY" -pubout)"

if [[ "$CERT_PUB" != "$KEY_PUB" ]]; then
    echo "ERROR: Certificate and private key do not match." >&2
    exit 1
fi

echo "NGINX_TLS_SETUP=PASS"
