"""按服务隔离密钥。签名绑定请求体、路径、时间和随机数。"""
import hashlib
import hmac
import time
import secrets


def sign(key, stamp, method, path, body):
    data = "\n".join((stamp, method, path, hashlib.sha256(body).hexdigest()))
    return hmac.new(key.encode(), data.encode(), "sha256").hexdigest()


def headers(key, method, path, body):
    stamp = f"{int(time.time())}.{secrets.token_hex(16)}"
    return {"X-Ava-Stamp": stamp, "X-Ava-Signature": sign(key, stamp, method, path, body)}
