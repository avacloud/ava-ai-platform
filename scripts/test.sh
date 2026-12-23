#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export BASE_URL=${BASE_URL:-https://${BACKEND_DOMAIN:?}/ava-ai-platform/v1}
: "${API_KEY:?}"
scripts/ready.sh
.venv/bin/python tests/bench.py
.venv/bin/python tests/business.py
.venv/bin/python tests/limits.py
