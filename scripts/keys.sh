#!/bin/bash
set +x
source "$(dirname "$0")/target.sh" gateway
for name in gateway llm vlm ocr embedding; do
    cf app "ava-ai-$name" --guid >/dev/null || cf create-app "ava-ai-$name"
done
python3 scripts/keys.py "$@"
