"""合成单据覆盖 OCR、视觉问答、向量化和 SDK。"""
import base64
import io
import json
import os
import time

import httpx
from openai import OpenAI
from PIL import Image, ImageDraw, ImageFont

base = os.environ["BASE_URL"]
key = os.environ["API_KEY"]
sdk = OpenAI(base_url=base, api_key=key, timeout=150, max_retries=0)
assert httpx.get(base+"/models").status_code == 401
print([m.id for m in sdk.models.list()])
pic = Image.new("RGB", (760, 340), "white")
draw = ImageDraw.Draw(pic)
font = ImageFont.truetype(os.getenv("FONT", "/System/Library/Fonts/STHeiti Medium.ttc"), 42)
for i, line in enumerate(["采购订单 Purchase Order", "订单号 Order ID: A123", "数量 Qty: 42", "金额 Amount: 168.00"]):
    draw.text((35, 14+i*78), line, font=font, fill="black")
buf = io.BytesIO()
pic.save(buf, format="PNG")
image = "data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode()
instruction = "只使用以下三个英文键名，必须完全一致且不得翻译或添加前缀。id 表示订单号，qty 表示数量，amount 表示金额。输出格式为 {\"id\": \"字符串\", \"qty\": 0, \"amount\": 0.0}。用图片或单据中的实际值替换示例值。"
errors = []
for name in ("embeddings", "ocr", "documents/extract", "ava-vision"):
    start = time.monotonic()
    try:
        if name == "embeddings":
            result = sdk.embeddings.create(model="ava-embedding", input=["采购订单", "采购单", "明天天气"])
            a, b, c = [x.embedding for x in result.data]
            print(name, time.monotonic()-start, len(a), sum(x*y for x,y in zip(a,b)), sum(x*y for x,y in zip(a,c)))
            assert len(a) == 512 and sum(x*(y-z) for x,y,z in zip(a,b,c)) > 0
            continue
        if name == "ava-vision":
            response = sdk.chat.completions.create(model=name, temperature=0, max_tokens=128,
                response_format={"type":"json_object"}, messages=[{"role":"user","content":[
                    {"type":"text","text":instruction},{"type":"image_url","image_url":{"url":image}}]}])
            fields = json.loads(response.choices[0].message.content)
            print(response.usage, getattr(response, "timings", None))
        else:
            res = httpx.post(base+"/"+name, json=dict(image=image, instruction=instruction),
                headers={"Authorization":"Bearer "+key}, timeout=150)
            res.raise_for_status()
            if name == "ocr":
                lines = [v["text"] for v in res.json()["lines"]]
                print(name, time.monotonic()-start, lines)
                assert all(word in "".join(lines) for word in ["采购", "Order", "A123", "42"])
                continue
            fields = res.json()["fields"]
        print(name, time.monotonic()-start, fields)
        assert fields == dict(id="A123",qty=42,amount=168)
    except Exception as exc:
        errors.append(name)
        print(name, type(exc).__name__, getattr(exc, "status_code", None))
assert not errors, errors
