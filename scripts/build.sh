#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
s=${1:-gateway}
case "$s" in bundle|llm|vlm|ocr|embedding|gateway) ;; *) exit 2 ;; esac
bash scripts/download_models.sh "$s"
out=.build/dist/$s
# 仅清理本脚本管理的分发目录，避免上次打包的模型或依赖残留。
mkdir -p .build/dist
python3 - "$out" <<'PY'
import pathlib, shutil, sys
folder = pathlib.Path(sys.argv[1])
if folder.exists():
    shutil.rmtree(folder)
folder.mkdir()
PY
# 白名单打包，避免将开发机配置和缓存纳入 droplet。
copy_service() {
    mkdir -p "$2"
    cp "services/$1/start.sh" "$2/"
    case "$1" in
        llm|vlm) cp "services/$1/model.env" "$2/" ;;
        *) cp "services/$1/app.py" "$2/" ;;
    esac
}
if [ "$s" = bundle ]; then
    for backend in llm vlm ocr embedding; do copy_service "$backend" "$out/$backend"; done
    cp services/gateway/{app.py,start.sh} "$out/"
    cp .build/embedding/{model.onnx,tokenizer.json} "$out/embedding/"
else
    copy_service "$s" "$out"
    if [ "$s" = embedding ]; then cp .build/embedding/{model.onnx,tokenizer.json} "$out/"; fi
fi
case "$s" in
    bundle|llm|vlm)
        cp .build/llama.tgz "$out/"
        if [ "${LOCAL_GGUF:-0}" = 1 ]; then
            if [ "$s" = bundle ]; then
                for backend in llm vlm; do cp models/$backend/*.gguf "$out/$backend/"; done
            else
                cp models/$s/*.gguf "$out/"
            fi
        fi ;;
esac
cp services/common/auth.py "$out/"
case "$s" in llm|vlm|ocr|embedding) cp services/common/proxy.{py,sh} "$out/" ;; esac
test -x .venv/bin/pip || python3 -m venv .venv
# cflinuxfs5 不含系统 Python。Buildpack 提供解释器，应用依赖随包上传。
runtime=3.11
echo "python-$runtime.x" > "$out/runtime.txt"
echo "# Dependencies are bundled in vendor/" > "$out/requirements.txt"
deps=(-r services/gateway/requirements.txt)
case "$s" in bundle|ocr) deps+=(-r services/ocr/requirements.txt) ;; esac
case "$s" in bundle|embedding) deps+=(-r services/embedding/requirements.txt) ;; esac
.venv/bin/pip install --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 \
    --python-version "$runtime" --implementation cp --only-binary=:all: --no-compile --no-deps --target "$out/vendor" "${deps[@]}"
test -d "$out/vendor/exceptiongroup"
test -n "$(find "$out/vendor/pydantic_core" -name "*cpython-${runtime/./}-x86_64-linux-gnu.so" -print -quit)"
case "$s" in bundle|ocr) (cd "$out/vendor/rapidocr_onnxruntime/models" && shasum -a 256 -c "$OLDPWD/services/ocr/checksums") ;; esac
