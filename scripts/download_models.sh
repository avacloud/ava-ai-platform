#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
fetch() {
    if [ ! -f "$2" ]; then
        curl -fsSL --retry 3 "$1" -o "$2.partial"
        echo "$3  $2.partial" | shasum -a 256 -c -
        mv "$2.partial" "$2"
    fi
    echo "$3  $2" | shasum -a 256 -c -
}
mkdir -p .build/embedding
case ${1:-bundle} in
    llm|vlm|bundle)
        fetch https://github.com/ggml-org/llama.cpp/releases/download/b13642/llama-b13642-bin-ubuntu-x64.tar.gz .build/llama.tgz 2facaca94bc20f10f734bfdc1d27b031cb1f9b1f7d07b996392d109edcd4e36a ;;
esac
case ${1:-bundle} in
    embedding|bundle)
        fetch https://huggingface.co/Xenova/bge-small-zh-v1.5/resolve/main/onnx/model_quantized.onnx .build/embedding/model.onnx 15b717c382bcb518ba457b93ea6850ede7f4f1cd8937454aa06972366cd19bcc
        fetch https://modelscope.cn/models/BAAI/bge-small-zh-v1.5/resolve/master/tokenizer.json .build/embedding/tokenizer.json 48cea5d44424912a6fd1ea647bf4fe50b55ab8b1e5879c3275f80e339e8fae26 ;;
esac
if [ "${LOCAL_GGUF:-0}" = 1 ]; then
    for s in llm vlm; do
        [ "${1:-bundle}" = "$s" ] || [ "${1:-bundle}" = bundle ] || continue
        (source services/$s/model.env
         mkdir -p models/$s
         fetch "$MODEL_URL" models/$s/model.gguf "$MODEL_SHA"
         if [ -n "${PROJECTOR_URL:-}" ]; then fetch "$PROJECTOR_URL" models/$s/projector.gguf "$PROJECTOR_SHA"; fi)
    done
fi
