#!/bin/bash
# 共享域名在应用停机时可能返回其他应用的登录页面，不能只判断状态码。
set -eo pipefail
base=${BASE_URL:-https://${BACKEND_DOMAIN:?}/ava-ai-platform/v1}
curl -sS --max-time 10 "${base%/v1}/ready" | python3 -c '
import json, sys
try:
    states = json.load(sys.stdin)
except ValueError:
    sys.exit("未取得网关就绪信息")
if not isinstance(states, dict) or set(states) != {"ava-text","ava-vision","ava-ocr","ava-embedding"}:
    sys.exit("未知网关响应")
print(states)
if not all(states[name] is True for name in (sys.argv[1:] or states)):
    sys.exit("所需模型尚未就绪")' "$@"
