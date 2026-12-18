#!/usr/bin/env bash
# Consume generated fictional examples across a CLI-only boundary.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONDONTWRITEBYTECODE=1
consumer=research/commerce/consumer
wse_cli() { python3 -m wse.commerce "$@"; }

wse_cli list | node -e '
for (const c of JSON.parse(require("node:fs").readFileSync(0)).cases) {
  if (![c.id, c.previous ?? "none"].every(id => /^[a-z][a-z0-9-]*$/.test(id))) process.exit(2)
  console.log(c.id, c.previous ?? "none")
}' | while read -r id prior; do
  printf '%s %s\n' "$id" "$prior"
  wse_cli example "$id"
  if [[ "$prior" = none ]]; then
    wse_cli demo "$id"
  else
    wse_cli example "$prior"
    wse_cli pair "$id"
  fi
done | node "$consumer/catalog.mjs"
