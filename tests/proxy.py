"""离线检查代理边界和签名有效期。"""
import asyncio
import os
import secrets
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"services/common"))
os.environ.update(SERVICE="llm", SERVICE_KEY=secrets.token_hex(32))
from auth import headers, sign
import proxy


async def test():
    async def mock(req):
        assert req.url.host == "127.0.0.1" and req.url.port == 8100
        assert "authorization" not in req.headers and "x-ava-signature" not in req.headers
        return httpx.Response(200, json={"ok": True})

    await proxy.client.aclose()
    path = "/ava-llm/v1/chat/completions"
    async with httpx.AsyncClient(transport=httpx.MockTransport(mock), base_url="http://127.0.0.1:8100") as worker, \
               httpx.AsyncClient(transport=httpx.ASGITransport(app=proxy.app), base_url="https://test") as client:
        proxy.client = worker
        async def post(h):
            return (await client.post(path, content=b"{}", headers=h)).status_code
        assert await post({}) == 401
        assert await post(headers("wrong", "POST", path, b"{}")) == 401
        assert await post(headers(proxy.key, "POST", path, b"other")) == 401
        stamp = f"{int(time.time())-120}.{secrets.token_hex(16)}"
        assert await post({"X-Ava-Stamp":stamp, "X-Ava-Signature":sign(proxy.key, stamp, "POST", path, b"{}")}) == 401
        good = headers(proxy.key, "POST", path, b"{}")
        assert await post(good) == 200
        assert await post(good) == 401
        assert (await client.post("/ava-llm/v1/ocr")).status_code == 404


asyncio.run(test())
