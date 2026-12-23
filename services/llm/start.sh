set -eu
source model.env
[ -n "${RUNTIME:-}" ] || tar xzf llama.tgz
export LD_LIBRARY_PATH="${RUNTIME:-$PWD/llama-b13642}"
server=$LD_LIBRARY_PATH/llama-server
"$server" --version
fetch() {
    if [ ! -f "$3" ]; then
        for attempt in 1 2 3; do
            if curl -fsSL -C - --max-time "${DOWNLOAD_TIMEOUT:-420}" --connect-timeout 10 \
                -w 'download %{http_code} %{size_download} %{time_total}\n' "$1" -o "$3.partial"; then
                mv "$3.partial" "$3"
                break
            fi
            sleep "$attempt"
        done
    fi
    echo "$2  $3" | sha256sum -c -
}
fetch "$MODEL_URL" "$MODEL_SHA" model.gguf
if [ -n "${PROJECTOR_URL:-}" ]; then
    fetch "$PROJECTOR_URL" "$PROJECTOR_SHA" projector.gguf
    set -- --mmproj projector.gguf
else
    set -- --reasoning off
fi
echo "loading $ALIAS $(date +%s)"
exec "$server" -m model.gguf -a "$ALIAS" --host "${HOST:-0.0.0.0}" --port "$PORT" -ngl 0 -c "${CONTEXT:-8192}" -np "${PARALLEL:-1}" -t "${THREADS:-4}" --no-ui --log-disable "$@"
