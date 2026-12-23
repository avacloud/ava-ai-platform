# CN40 独立服务架构

客户端通过 HTTPS 将 Bearer API Key 发送给 ava-ai-gateway。网关验证客户端、限制请求大小和并发，按逻辑模型转发。默认允许一个执行中的请求和八个排队请求。SSE 占用并发槽直至转发结束。

|逻辑模型|CF 应用|同域名 HTTPS 路径|申请内存|
|---|---|---|---|
|统一入口|ava-ai-gateway|/ava-ai-platform|1G|
|ava-text|ava-ai-llm|/ava-llm|8G|
|ava-vision|ava-ai-vlm|/ava-vlm|8G|
|ava-ocr|ava-ai-ocr|/ava-ocr|2G|
|ava-embedding|ava-ai-embedding|/ava-embedding|2G|

每个后端的鉴权代理监听 CF 分配的 PORT，模型仅监听 127.0.0.1:8100。代理和模型共同启动，任何一个退出均触发容器重启。各应用可单独更新或停止。独立网关经同一自定义域名反向访问路由，未使用 C2C、WebSocket 或额外服务。

## 安全边界

五条路径均为公网路由。业务调用方只应访问网关。四个后端使用各自独立的 SERVICE_KEY，网关对应 LLM_KEY、VLM_KEY、OCR_KEY、EMBEDDING_KEY。代理只接受对应的推理路径和健康探测。签名覆盖时间戳、随机数、方法、路径和正文摘要，采用 HMAC-SHA256。60 秒时间窗内使用单进程缓存拒绝已见签名。重启会清空缓存，多实例扩容前须评估共享防重放机制。应用密钥不随请求发送。

网关在发业务内容前先用签名健康请求核对应用名和本次随机标识。停机时根路由可能返回其他应用的登录页。探测不能消除检查后切换路由的竞态，HTTPS 在平台入口终止，路径路由不等于网络隔离。开发测试仅使用合成数据，正式接入前应配置独立域名并评审服务认证。不要打印 CF 环境配置或保留原始部署日志。

LLM_URL、VLM_URL、OCR_URL、EMBEDDING_URL 可覆盖包含服务路径的 HTTPS 地址。TEXT_MODEL、VISION_MODEL 控制上游逻辑名称。单据提取依次调用 OCR 与文本服务。向量示例使用内存点积检索。XSUAA、HANA 持久化和外部模型暂未启用。
