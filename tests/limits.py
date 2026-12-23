"""仅向已就绪的测试网关发送合成无效输入。"""
import os
import httpx

base = os.environ["BASE_URL"]
with httpx.Client(base_url=base+"/", headers={"Authorization":"Bearer "+os.environ["API_KEY"]}) as client:
    for path, data in [
        ("ocr", {"image":"data:image/png;base64,AA=="}),
        ("ocr", {"image":"https://example.invalid/image"}),
        ("chat/completions", {"model":"ava-pro","messages":[]}),
        ("chat/completions", {"model":"ava-text","messages":[],"max_tokens":100000}),
        ("embeddings", {"model":"ava-embedding","input":["订单"]*17}),
    ]:
        result = client.post(path, json=data)
        assert result.status_code == 400 and "error" in result.json()
print("输入限制验证通过")
