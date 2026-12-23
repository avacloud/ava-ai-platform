"""为本项目已存在的 CF 应用配置独立密钥，不打印或落盘。"""
import json
import os
import secrets
import subprocess
import sys


def cf(*args):
    return subprocess.check_output(["cf", *args], stderr=subprocess.DEVNULL, text=True).strip()


def environment(app):
    guid = cf("app", app, "--guid")
    return json.loads(cf("curl", "/v3/apps/"+guid+"/env"))["environment_variables"] or {}


def set_secret(app, name, value):
    # 通过标准输入传递密钥，避免进入命令行参数和进程列表。
    path = "/v3/apps/" + cf("app", app, "--guid") + "/environment_variables"
    response = subprocess.run(["cf", "curl", path, "-X", "PATCH", "-d", "@/dev/stdin"],
                              input=json.dumps({"var": {name: value}}), text=True, capture_output=True)
    if response.returncode or json.loads(response.stdout).get("var", {}).get(name) != value:
        sys.exit("配置失败 "+app+" "+name)


gateway = "ava-ai-gateway"
if sys.argv[1:] == ["--gateway"]:
    set_secret(gateway, "API_KEY", os.environ["API_KEY"])
    sys.exit(0)
current = environment(gateway)
for service in ("llm","vlm","ocr","embedding"):
    app = "ava-ai-"+service
    name = service.upper()+"_KEY"
    previous = environment(app).get("SERVICE_KEY")
    rotate = "--rotate" in sys.argv
    key = secrets.token_hex(32) if rotate else previous or current.get(name) or secrets.token_hex(32)
    if rotate or not previous:
        set_secret(app, "SERVICE_KEY", key)
    if current.get(name) != key:
        set_secret(gateway, name, key)
    print(service, "配置完成")
