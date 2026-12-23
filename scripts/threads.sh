#!/bin/bash
# 仅发送合成问题，在同一个 CF 任务中复用已校验的权重。
source "$(dirname "$0")/target.sh" llm
code=$(base64 <tests/bench.py | tr -d '\n')
cf run-task "$app" -m 6G -k 6G --name threads --command "
set -eu
export PORT=8080
for n in 2 4 8; do
    echo THREADS=\$n
    THREADS=\$n bash start.sh &
    pid=\$!
    trap 'kill \$pid || true' EXIT
    until curl -fs http://127.0.0.1:8080/health; do kill -0 \$pid; sleep 1; done
    echo $code | base64 -d | python3 -
    grep -E 'VmRSS|VmHWM' /proc/\$pid/status
    kill \$pid
    wait \$pid || true
    trap - EXIT
done"
