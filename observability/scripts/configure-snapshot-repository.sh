#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "Registering snapshot repository..."

docker compose exec -T elasticsearch sh -c '
curl -fsS \
  --cacert config/certs/ca/ca.crt \
  -u "elastic:$ELASTIC_PASSWORD" \
  -X PUT \
  -H "Content-Type: application/json" \
  "https://localhost:9200/_snapshot/crm_logs_archive?pretty" \
  --data-binary @-
' <<'JSON'
{
  "type": "fs",
  "settings": {
    "location": "/usr/share/elasticsearch/snapshots",
    "compress": true
  }
}
JSON

echo "Verifying snapshot repository..."

docker compose exec -T elasticsearch sh -c '
curl -fsS \
  --cacert config/certs/ca/ca.crt \
  -u "elastic:$ELASTIC_PASSWORD" \
  -X POST \
  "https://localhost:9200/_snapshot/crm_logs_archive/_verify?pretty"
'

echo "SNAPSHOT_REPOSITORY=PASS"
