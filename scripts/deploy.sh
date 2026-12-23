#!/bin/bash
set +x
source "$(dirname "$0")/target.sh"
bash scripts/build.sh "$service"
manifest=services/$service/manifest.yml
if [ "$service" = bundle ]; then manifest=services/gateway/bundle.yml; fi
if [ "$app" = ava-ai-gateway ] && [ -n "${API_KEY:-}" ]; then
    cf app "$app" --guid >/dev/null || cf create-app "$app"
    python3 scripts/keys.py --gateway
fi
set -o pipefail
# 迁移时可显式使用滚动部署，原实例保持运行直到新实例健康。
set -- --var "domain=${BACKEND_DOMAIN:?}" -f "$manifest" -p ".build/dist/$service"
if [ "${ROLLING:-0}" = 1 ]; then set -- "$@" --strategy rolling; fi
cf push "$@" 2>&1 | awk '/^(FAILED|OK|Instances starting|Staging app|Uploading files|Packaging files|Manifest applied|Waiting for app|#0 )/{ print; fflush() }'
