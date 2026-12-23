# 模型和发行物

|用途|来源及许可|文件字节数|
|---|---|---:|
|推理引擎|[llama.cpp b13642](https://github.com/ggml-org/llama.cpp/releases/tag/b13642)，MIT，Linux x64，提交 b580dc116|见下载脚本|
|中文|[Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF)，Apache-2.0，Q4_K_M|2497280256|
|视觉|[Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF)，Apache-2.0，Q4_K_M 加 Q8_0 投影|2497281664 + 453974304|
|OCR|[RapidOCR 1.4.4](https://pypi.org/project/rapidocr-onnxruntime/1.4.4/)，Apache-2.0，PP-OCRv4 检测识别和 v2 方向分类|4745517 + 10857958 + 585532|
|向量|[BGE-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5)，MIT，[Xenova ONNX 量化](https://huggingface.co/Xenova/bge-small-zh-v1.5)|24010842 + 439125|

两个 model.env 固定 ModelScope 文件路径与 SHA-256。上游 master 变更后校验失败会终止启动。替换模型须同步设置 MODEL_URL、MODEL_SHA 和必要的 PROJECTOR_URL、PROJECTOR_SHA。联调包应分别修改两个 model.env 的默认值，避免两个进程继承同一 URL。脚本 scripts/download_models.sh 校验发行包、向量权重和分词器。OCR 权重由 services/ocr/checksums 校验。

采用 [llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) 的 CPU 动态后端，禁用 GPU 和 Web UI。Qwen3 使用 --reasoning off，文本和视觉上下文均为 8192，单槽，4 线程。PP-OCRv4 随 Python 包分发，便于离线启动。未对 PP-OCRv5 和 Qwen2.5-VL 进行性能排名。
