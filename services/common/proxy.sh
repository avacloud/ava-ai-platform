set -eu
: "${SERVICE_KEY:?}" "${SERVICE:?}"
export PYTHONPATH="$PWD/vendor" OPENBLAS_NUM_THREADS=1
( unset SERVICE_KEY; export HOST=127.0.0.1 PORT=8100; exec bash start.sh ) &
trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
python3 -m uvicorn proxy:app --host 0.0.0.0 --port "$PORT" --no-access-log &
wait -n
exit 1
