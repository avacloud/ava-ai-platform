"""在独立 CF 任务内测量 Python 后端进程。"""
import io
import json
import os
import resource
import subprocess
import sys
import time
import urllib.request

from PIL import Image, ImageDraw, ImageFont

service = sys.argv[1]
base = "http://127.0.0.1:8080"
if service == "ocr":
    picture = Image.new("RGB", (500, 150), "white")
    ImageDraw.Draw(picture).text((24, 24), "Order A123", fill="black",
        font=ImageFont.load_default(size=48))
    buf = io.BytesIO()
    picture.save(buf, format="PNG")
    data = buf.getvalue()
else:
    data = json.dumps({"input": ["采购订单", "仓库"]}).encode()
start = time.monotonic()
proc = subprocess.Popen(["bash", "start.sh"], env=dict(os.environ, PORT="8080"))
try:
    for i in range(200):
        try:
            urllib.request.urlopen(base+"/health", timeout=1).close()
            break
        except OSError:
            time.sleep(.05)
    load = time.monotonic()-start
    req = urllib.request.Request(base+("/v1/ocr" if service=="ocr" else "/v1/embeddings"), data, {"Content-Type":"application/json"})
    start = time.monotonic()
    result = json.load(urllib.request.urlopen(req, timeout=45))
    elapsed = time.monotonic()-start
    assert result.get("lines") or result.get("data")
finally:
    proc.terminate()
    proc.wait()
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
print("MEASURE", service, load, elapsed, usage.ru_maxrss, usage.ru_utime+usage.ru_stime)
