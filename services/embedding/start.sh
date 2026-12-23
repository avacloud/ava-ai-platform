set -eu
export PYTHONPATH="${PYTHONPATH:-$PWD/vendor}"
exec python3 -m uvicorn app:app --host "${HOST:-0.0.0.0}" --port "$PORT" --no-access-log
