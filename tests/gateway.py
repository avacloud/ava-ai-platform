"""离线验证入口限制、队列和流式转发，不调用真实模型。"""
import asyncio
import os
import secrets
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"services/gateway"))
os.environ.update(BACKEND_DOMAIN="test.invalid", API_KEY=secrets.token_hex(32), QUEUE="0", CONCURRENCY="1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"services/common"))
os.environ["LOCAL_BUNDLE"] = "1"
import app as gateway


async def test():
    entered, finish = asyncio.Event(), asyncio.Event()

    async def backend(request):
        entered.set()
        await finish.wait()
        return httpx.Response(200, headers={"content-type":"text/event-stream"}, content=b"data: [DONE]\n\n")

    await gateway.client.aclose()
    async with httpx.AsyncClient(transport=httpx.MockTransport(backend)) as worker, \
               httpx.AsyncClient(transport=httpx.ASGITransport(app=gateway.app),
                                 base_url="https://test/ava-ai-platform/v1/") as client:
        gateway.client = worker
        assert (await client.get("models")).status_code == 401
        client.headers["Authorization"] = "Bearer "+os.environ["API_KEY"]
        assert len((await client.get("models")).json()["data"]) == 4
        for url in ("https://example.org/private", "file:///etc/passwd", "data:image/png;base64,!!!"):
            assert (await client.post("ocr", json={"image": url})).status_code == 400
        assert (await client.post("ocr", content=b"x"*(gateway.max_bytes+1))).status_code == 413
        data = dict(model="ava-text", messages=[dict(role="user", content="你好")], stream=True)
        pending = asyncio.create_task(client.post("chat/completions", json=data))
        await asyncio.wait_for(entered.wait(), 2)
        assert (await client.post("chat/completions", json=data)).status_code == 429
        finish.set()
        assert (await pending).text == "data: [DONE]\n\n"
        assert (await client.post("chat/completions", json=data)).status_code == 200
        assert gateway.queue.empty()


asyncio.run(test())
