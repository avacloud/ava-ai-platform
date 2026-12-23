# ava-ai-gateway

统一入口，独立模式 1G，联调模式 14G。默认经 HTTPS 调用四个独立后端，更新前请确认服务密钥已配置。

在仓库根目录执行以下操作。

```bash
scripts/build.sh gateway
scripts/deploy.sh gateway
scripts/status.sh gateway
scripts/stop.sh gateway
scripts/start.sh gateway
```

详见[部署文档](../../docs/deployment.md)。
