# HTTP 调用

公共前缀为 https://ai.example.com/ava-ai-platform 。健康检查使用 GET /health，仅反映网关进程存活。除 GET /ready 外的业务接口使用 Authorization 请求头和 Bearer 密钥。

|路径|输入与输出|
|---|---|
|GET /ready|无需鉴权，四个上游健康检查均通过时返回 HTTP 200，否则返回 503|
|GET /v1/models|已配置的逻辑名称，冷启动期间可能暂不可用|
|POST /v1/chat/completions|ava-text 或 ava-vision，支持 messages、tools、stream 和 response_format|
|POST /v1/ocr|image 为 PNG 或 JPEG Data URL，返回 lines，每行包含 box、text、confidence|
|POST /v1/documents/extract|同 OCR，可加 instruction 描述字段。返回 fields 和 lines|
|POST /v1/embeddings|ava-embedding，input 为字符串或最多 16 个字符串，每项最多 512 tokens，返回 512 维单位向量|

视觉 messages 的 content 使用 text 和 image_url 数组，url 仅接受 data:image/png;base64, 或 data:image/jpeg;base64, 开头的内容。默认请求上限 6 MiB，单图 4096000 像素。详见 tests/business.py。文档接口接受图片，PDF 需调用方先逐页转换。提取结果应按业务规则复核。

```bash
scripts/ready.sh || exit 1
curl -fsS "$BASE_URL/models" -H "Authorization: Bearer $API_KEY"
curl -N "$BASE_URL/chat/completions" -H "Authorization: Bearer $API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"ava-text","stream":true,"messages":[{"role":"user","content":"你好"}]}'
```

401 表示凭据错误，413 表示请求过大，429 表示排队超限，503 表示无法连接后端，504 表示排队或上游网络操作超时。流开始后断线需调用方处理。模型生成上限默认 2048 tokens。网关不执行模型提出的工具调用。

对于固定字段，建议 instruction 写明键名和类型，例如“仅返回 id、qty、amount 三个英文键，分别表示订单号、数量和金额。严格按示例格式输出 {\"id\":\"字符串\",\"qty\":0,\"amount\":0.0}，用单据实际值替换示例值。”服务仅保证尝试解析 JSON，调用方应验证业务字段。
