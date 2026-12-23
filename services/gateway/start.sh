set -eu
export PYTHONPATH="$PWD/vendor"
export OPENBLAS_NUM_THREADS=1
if [ -f llama.tgz ]; then
    export LOCAL_BUNDLE=1
    tar xzf llama.tgz
    export RUNTIME="$PWD/llama-b13642"
    export HOST=127.0.0.1
    export LLM_URL=http://127.0.0.1:8101 VLM_URL=http://127.0.0.1:8102 OCR_URL=http://127.0.0.1:8103 EMBEDDING_URL=http://127.0.0.1:8104
    (cd llm && PORT=8101 bash start.sh) &
    (cd vlm && PORT=8102 bash start.sh) &
    (cd ocr && PORT=8103 bash start.sh) &
    (cd embedding && PORT=8104 bash start.sh) &
    trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
    python3 -m uvicorn app:app --host 0.0.0.0 --port "$PORT" --no-access-log &
    wait -n
    exit 1
fi
exec python3 -m uvicorn app:app --host 0.0.0.0 --port "$PORT" --no-access-log
