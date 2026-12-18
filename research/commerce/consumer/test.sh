#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONDONTWRITEBYTECODE=1
consumer=research/commerce/consumer
wse_cli() { python3 -m wse.commerce "$@"; }
synthetic() { wse_cli example "$1" | node "$consumer/variant.mjs" "$2"; }

{
  wse_cli schema request
  wse_cli schema result
  wse_cli schema change
  wse_cli pair network
  wse_cli demo late-correction
  wse_cli demo meter
  wse_cli demo credit
  synthetic export provenance | wse_cli evaluate -
  synthetic export provenance
  synthetic advance retrospective | wse_cli evaluate -
  for variant in 991 992 993 ceiling; do
    synthetic advance "$variant" | wse_cli evaluate -
  done
} | node "$consumer/tests.mjs" --live

# Check the CLI wrapper's exit and output behavior separately.
node "$consumer/check.mjs" "$consumer/export.report.json" --request cases/commerce/export.json \
  --challenge end-user --expect d44045e61f7b69147c10f46448d863f294f9b5543621fba340d5e098049075ee >/dev/null
if bad=$(printf '{"untrusted-field":1}' | node "$consumer/check.mjs" - 2>&1); then
  exit 1
else
  [[ $? = 2 && "$bad" = '{"rejected":"version"}' ]]
fi
echo 'CLI exit check passed.'
