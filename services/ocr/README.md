# ava-ai-ocr

RapidOCR CPU 服务，2G 内存。内部 POST /v1/ocr 接受图片二进制。模型摘要见 checksums。

在仓库根目录执行以下操作。

```bash
scripts/build.sh ocr
scripts/deploy.sh ocr
scripts/status.sh ocr
scripts/stop.sh ocr
scripts/start.sh ocr
```

详见[部署文档](../../docs/deployment.md)。
