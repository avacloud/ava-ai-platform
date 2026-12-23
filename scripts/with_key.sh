#!/bin/bash
# 只在当前进程树内传入 CF 中的密钥，禁止调试回显。
set +x
set -eo pipefail
source "$(dirname "$0")/target.sh" gateway
export BASE_URL=https://${BACKEND_DOMAIN:?}/ava-ai-platform/v1
cf app ava-ai-gateway | awk '/^routes:/{print $2}' | grep -Fxq "$BACKEND_DOMAIN/ava-ai-platform"
case "$1" in
    chat|stream) scripts/ready.sh ava-text ;;
    rag) scripts/ready.sh ava-text ava-embedding ;;
    *) scripts/ready.sh ;;
esac
API_KEY=$(cf curl "/v3/apps/$(cf app ava-ai-gateway --guid)/env" | python3 -c 'import sys,json; print(json.load(sys.stdin)["environment_variables"]["API_KEY"])')
export API_KEY
case "$1" in
    test) exec scripts/test.sh ;;
    chat|rag) exec .venv/bin/python "examples/$1.py" ;;
    business|stream) exec .venv/bin/python "tests/$1.py" ;;
    *) exit 2 ;;
esac
