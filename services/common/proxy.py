"""只开放当前服务的一个推理端点。CF 健康检查直接访问容器根路径。"""
import hmac
import os
import time
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import Response, StreamingResponse
from auth import sign

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
service = os.environ["SERVICE"]
key = os.environ["SERVICE_KEY"]
if len(key) < 32:
    raise RuntimeError("服务密钥过短")
path = {"llm":"chat/completions", "vlm":"chat/completions", "ocr":"ocr", "embedding":"embeddings"}[service]
prefix = "/ava-"+service
client = httpx.AsyncClient(base_url="http://127.0.0.1:8100", timeout=150, trust_env=False)
used = {}


@app.get("/health")
async def health():
    try:
        if (await client.get("/health", timeout=2)).status_code == 200:
            return {"status":"ok"}
    except httpx.HTTPError:
        pass
    return Response(status_code=503)


@app.get(prefix+"/health")
@app.post(prefix+"/v1/"+path)
async def forward(request: Request):
    stamp = request.headers.get("x-ava-stamp", "")
    signature = request.headers.get("x-ava-signature", "")
    ts, _, nonce = stamp.partition(".")
    if not (len(ts)==10 and ts.isascii() and ts.isdigit() and len(nonce)==32 and len(signature)==64):
        return Response(status_code=401)
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > int(os.getenv("MAX_BACKEND_BYTES", "8388608")):
            return Response(status_code=413)
    now = time.time()
    expected = sign(key, stamp, request.method, request.url.path, body)
    if abs(now-int(ts)) > 60 or not hmac.compare_digest(signature.encode(), expected.encode()):
        return Response(status_code=401)
    for item in list(used):
        if used[item] < now:
            del used[item]
    if stamp in used:
        return Response(status_code=401)
    used[stamp] = int(ts)+60
    if request.method == "GET":
        result = await health()
        return {"service":service, "stamp":stamp} if isinstance(result, dict) else result
    req = client.build_request("POST", "/v1/"+path, content=bytes(body),
                               headers={"Content-Type":"application/octet-stream" if service=="ocr" else "application/json"})
    try:
        res = await client.send(req, stream=True)
    except httpx.HTTPError:
        return Response(status_code=503)
    if not res.is_success:
        await res.aclose()
        return Response(status_code=res.status_code)

    async def stream():
        try:
            async for data in res.aiter_bytes():
                yield data
        finally:
            await res.aclose()
    return StreamingResponse(stream(), media_type=res.headers.get("content-type","application/json"))
