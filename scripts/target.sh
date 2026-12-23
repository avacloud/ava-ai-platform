#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
target=$(cf target)
grep -Fq https://api.cf.cn40.platform.sapcloud.cn <<< "$target"
[[ "$(awk '/^org:/{sub(/^org: +/,"");print}' <<< "$target")" = "${CF_ORG:?}" ]]
grep -Eq '^space: +dev *$' <<< "$target"
service=${1:-gateway}
case "$service" in
    bundle) app=ava-ai-gateway ;;
    llm|vlm|ocr|embedding|gateway) app=ava-ai-$service ;;
    *) exit 2 ;;
esac
