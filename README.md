# ava-ai-platform

面向 IBAS、AVA Agent 和业务应用的 CPU 推理服务。开发环境为 SAP BTP Cloud Foundry 中国区 CN40 的 dev 空间，使用开源权重和现有计算配额。没有创建付费服务实例或调用商业模型。

## 访问和测试

OpenAI SDK 的 base_url 为 `https://ai.example.com/ava-ai-platform/v1`。当前使用共享域名的独立路径。**停机期间路径可能回落到其他应用的登录页面**。在发送凭据前检查 `/ava-ai-platform/ready` 返回四项均为 true 的 JSON。当前入口仅用于开发测试，接入真实业务前应配置独立域名和证书。

有 CF 开发权限的用户可在仓库根目录执行以下命令，无需打印 API 密钥。

先在当前终端导出目标组织和已绑定的域名，替换示例值。不要提交本地配置。

```bash
export CF_ORG="目标组织全名"
export BACKEND_DOMAIN=ai.example.com
python3 -m venv .venv
.venv/bin/pip install -r tests/requirements.txt
scripts/login.sh
scripts/ready.sh
scripts/with_key.sh chat
scripts/with_key.sh stream
scripts/with_key.sh test
scripts/with_key.sh rag
```

已登录目标空间时可跳过登录。图像回归使用 macOS 黑体，其他平台通过 FONT 指向支持中文的字体。普通客户端从安全渠道获取密钥后设置 BASE_URL、API_KEY，参见 [Python 示例](examples/chat.py) 和 [HTTP 接口](docs/api.md)。

## 运行方式

部署目标为 cflinuxfs5，使用 Python Buildpack 提供 Python 3.11。请用 scripts/build.sh 生成与 Linux x86_64 匹配的部署包。已有应用可按[滚动更新说明](docs/deployment.md#cflinuxfs5-构建与滚动更新)逐个更新。

- 默认运行五个独立应用。网关 1G、文本 8G、视觉 8G、OCR 2G、向量 2G，共 21G。后端通过公开 HTTPS 路由和独立签名认证通信，模型程序仅在容器回环地址监听。
- 使用 scripts/status.sh llm 查看单个服务，scripts/stop.sh vlm 释放视觉模型内存，scripts/start.sh vlm 恢复。服务名可选 gateway、llm、vlm、ocr、embedding，省略时仅操作 gateway。
- scripts/ready.sh 检查全部后端。只需文本时使用 scripts/ready.sh ava-text。scripts/with_key.sh stream 测试流式响应和工具调用。
- 部署先阅读[部署与密钥管理](docs/deployment.md)。[运行架构](docs/architecture.md) · [模型和校验](docs/models.md) · [实测数据](docs/benchmark.md)

向量检索示例使用内存中的合成资料。XSUAA、外部模型和 HANA 持久化未启用。
