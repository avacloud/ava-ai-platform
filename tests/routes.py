"""通过 CF 读取服务凭据，验证真实独立路由，绝不打印密钥或响应正文。"""
import os
import subprocess
import sys
import json
from pathlib import Path
import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"services/common"))
from auth import headers


def cf(*args):
    return subprocess.check_output(["cf", *args], text=True).strip()


guid = cf("app", "ava-ai-gateway", "--guid")
keys = json.loads(cf("curl", "/v3/apps/"+guid+"/env"))["environment_variables"]
paths = dict(llm="chat/completions", vlm="chat/completions", ocr="ocr", embedding="embeddings")
with httpx.Client(base_url="https://"+os.environ["BACKEND_DOMAIN"], timeout=10) as client:
    for service in sys.argv[1:] or paths:
        key = keys[service.upper()+"_KEY"]
        path = "/ava-"+service
        health = path+"/health"
        sig = headers(key, "GET", health, b"")
        res = client.get(health, headers=sig)
        print(service, "签名健康检查", res.status_code)
        assert res.status_code == 200 and res.json()=={"service":service,"stamp":sig["X-Ava-Stamp"]}
        assert client.get(health, headers=sig).status_code == 401
        endpoint = path+"/v1/"+paths[service]
        assert client.post(endpoint, content=b"{}").status_code == 401
        bad = headers(key, "POST", endpoint, b"invalid")
        assert client.post(endpoint, content=b"{}", headers=bad).status_code == 401
        print(service, "拒绝重放、匿名和正文篡改")
