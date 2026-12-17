#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "[1/2] Creating Logstash writer role..."

docker compose exec -T elasticsearch sh -c '
curl -fsS \
  --cacert config/certs/ca/ca.crt \
  -u "elastic:$ELASTIC_PASSWORD" \
  -X PUT \
  -H "Content-Type: application/json" \
  "https://localhost:9200/_security/role/logstash_crm_writer" \
  --data-binary @-
' <<'JSON'
{
  "cluster": ["monitor"],
  "indices": [
    {
      "names": ["crm-logs-v2-*"],
      "privileges": ["write", "create_index", "auto_configure"]
    }
  ]
}
JSON

echo
echo "[2/2] Creating Logstash user..."

python3 - <<'PY' | docker compose exec -T elasticsearch sh -c '
curl -fsS \
  --cacert config/certs/ca/ca.crt \
  -u "elastic:$ELASTIC_PASSWORD" \
  -X PUT \
  -H "Content-Type: application/json" \
  "https://localhost:9200/_security/user/logstash_crm" \
  --data-binary @-
'
import json
from pathlib import Path

password = None

for line in Path(".env").read_text().splitlines():
    if line.startswith("LOGSTASH_WRITER_PASSWORD="):
        password = line.split("=", 1)[1]
        break

if not password:
    raise SystemExit("LOGSTASH_WRITER_PASSWORD is missing")

print(json.dumps({
    "password": password,
    "roles": ["logstash_crm_writer"],
    "full_name": "CRM Logstash Writer",
    "enabled": True
}))
PY

echo
echo "LOGSTASH_USER_SETUP=PASS"
