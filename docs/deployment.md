# CN40 部署

使用 cf CLI、Bash、curl、shasum、Python 3 和 pip。目标为 CN40 的 dev，scripts/target.sh 会核对 API、组织和空间。仅在授权终端加载凭据，关闭命令回显。不要把 cf env 输出贴入工单。

## 初次部署

导出 CF_ORG（组织全名）和 BACKEND_DOMAIN（已绑定的主机名，不含协议和路径）。示例域名仅作占位，部署脚本会为 CF 清单传入 domain 参数。

准备至少 24 字节随机业务 API_KEY，仅注入部署终端的环境变量。不要把密钥写入文件、历史或命令行示例。scripts/keys.sh 在指定空间创建缺失的本项目应用，为四个后端和网关配对服务密钥，重复运行沿用已有值。CF 环境变量对有相应权限的空间成员可见。

```bash
scripts/login.sh
scripts/check_env.sh
scripts/keys.sh
for s in llm vlm ocr embedding gateway; do scripts/deploy.sh "$s" || break; done
scripts/ready.sh
.venv/bin/python tests/routes.py
scripts/with_key.sh test
scripts/with_key.sh stream
```

检查脚本最后的 network-policies 在 CN40 缺少权限，独立模式不依赖该功能。更新单个服务直接执行 scripts/deploy.sh llm 等。仅在需要设置业务密钥时为部署网关注入 API_KEY。部署脚本会过滤 CF 命令回显，禁止运行 bash -x、记录未经筛选的 cf push 输出或打印 cf env。更新服务密钥时在维护窗口执行 scripts/keys.sh --rotate，然后逐一重启四个后端和网关以加载新配置。只更新环境变量不会改变已运行的进程。

## 日常操作

scripts/start.sh、scripts/stop.sh、scripts/status.sh 和 scripts/deploy.sh 省略参数均只操作 gateway。其余可选 llm、vlm、ocr、embedding。scripts/ready.sh 返回四个应用的真实就绪情况，指定 ava-text 等逻辑名时仅要求所选模型就绪。业务应用在服务更新时暂停发送敏感内容，避免共享域名回落。独立模式共 21G，停止全部服务时先停网关。bundle 是原联调包回退模式，与 gateway 共用应用名，回退前先停止独立服务，防止超出配额。

模型重启会重新从 ModelScope 下载，cf logs ava-ai-llm --recent 可查看下载和摘要校验结果。LOCAL_GGUF=1 scripts/build.sh llm 可改为本地预取打包，未验证多 GB 上传。OCR 和向量权重随应用包部署。网络慢时应同时关注 CF 启动超时和下载超时。

## cflinuxfs5 构建与滚动更新

独立应用与备用联调包均使用 cflinuxfs5 和 python_buildpack。实测 CN40 的 cflinuxfs5 基础镜像不含 python3。构建脚本生成 runtime.txt 指定 python-3.11.x，依赖按相同 Python 版本下载 Linux x86_64 wheel 到 vendor，根目录 requirements.txt 仅用作构建包入口。请从仓库根目录执行脚本，避免直接推送 services 子目录。macOS 无需 Docker。升级解释器时须同步检查所有原生扩展和模型校验。

对已有应用执行滚动更新时先确认组织剩余配额能容纳该应用一个额外实例，等待上一轮实例释放后再更新大型模型。以 30G 配额和其他应用占用 1.75G 为例，剩余 7.25G，无法直接滚动更新 8G 的文本或视觉服务。可在维护窗口内暂停不使用的 2G 向量服务，更新完成并确认旧实例释放后恢复。也可接受短暂停机，使用普通更新。下列示例只迁移文本服务。

```bash
ROLLING=1 scripts/deploy.sh llm
scripts/status.sh llm
scripts/ready.sh ava-text
```

确认 cf app 输出的 stack 为 cflinuxfs5，实例 1/1 且 ready。全量验证使用 scripts/with_key.sh test、scripts/with_key.sh stream 和 .venv/bin/python tests/routes.py。滚动期间新旧实例并存，代理的防重放缓存仍只在单进程内有效。
