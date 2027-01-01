#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

POLICY_FILE="observability/elasticsearch/crm-logs-ilm-policy.json"

python3 -m json.tool "$POLICY_FILE" > /dev/null

echo "Installing ILM retention policy..."

docker compose exec -T elasticsearch sh -c '
curl -fsS \
  --cacert config/certs/ca/ca.crt \
  -u "elastic:$ELASTIC_PASSWORD" \
  -X PUT \
  -H "Content-Type: application/json" \
  "https://localhost:9200/_ilm/policy/crm-logs-retention?pretty" \
  --data-binary @-
' < "$POLICY_FILE"

echo "ILM_POLICY=PASS"
