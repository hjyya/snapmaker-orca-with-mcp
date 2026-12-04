# Snapmaker Orca with MCP

> **Snapmaker Orca 2.4.2 的二次开发版**：原生内置 [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) `v2.4.2-mcp.15` 分支的 MCP Remote API，让 AI Agent 直接读场景、改参数、切片、取 G-code 和渲染预览图，不必再靠截图和手工点击。

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE.txt)
[![Version](https://img.shields.io/badge/version-2.4.2--mcp.2-green.svg)](CHANGELOG.md)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64-lightgrey.svg)](README.md)

[English README](README.en.md) · [上游 OrcaSlicer README](docs/README.upstream.md) · [Remote API 说明](docs/REMOTE-API.md) · [下载安装包 / Releases](https://github.com/hjyya/snapmaker-orca-with-mcp/releases)

## 上游来源（重要）

本项目涉及三个上游，请勿混淆：

| 上游 | 角色 | 地址 |
|---|---|---|
| [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) | OrcaSlicer 主仓库（Snapmaker Orca 的更上游） | https://github.com/OrcaSlicer/OrcaSlicer |
| [Snapmaker/OrcaSlicer](https://github.com/Snapmaker/OrcaSlicer) | 本项目的直接基线：Snapmaker Orca 2.4.2 | https://github.com/Snapmaker/OrcaSlicer |
| [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) | **MCP Remote API 的来源**：`v2.4.2-mcp.15` 分支 | https://github.com/MaxEllis/OrcaSlicer |

MCP 客户端连接器是独立组件 [MaxEllis/orcaslicer-mcp](https://github.com/MaxEllis/orcaslicer-mcp)（PyPI 包名 `orcaslicer-mcp`），**不包含在本仓库中**；本仓库只提供服务端。详见 [NOTICE.md](NOTICE.md)。

## 为什么做这个

Snapmaker Orca 是 [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) 的分支（经 [Snapmaker/OrcaSlicer](https://github.com/Snapmaker/OrcaSlicer)）。它本身没有 Remote API，也没有插件系统；而 [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) 的 `v2.4.2-mcp.15` 分支已经带 Remote API，但源码直接搬过来编译不过——两个分支的 C++ API 已经产生漂移。结果是：想让 Agent 驱动切片，只能靠屏幕截图加人工操作，或者用脆弱的外部脚本去模拟点击。

本项目把上游那套 Remote API **移植进 Snapmaker Orca 的 GUI 进程**，以 HTTP/WebSocket 服务形式内置，而不是做成插件：

- `RemoteAPIServer.cpp/.hpp` 与上游逐字节一致，协议行为不漂移；
- 适配了本分支的 API 差异：`libslic3r_version.h`、`Camera::ViewAngleType`、`Tab::select_preset`、`Plater::reload_print`、`MoveVertex::time`、挤出机数量推断等；
- 增加自动发现文件，解决本 fork 的数据目录叫 `Snapmaker_Orca`、而连接器只找 `OrcaSlicer` 导致零配置发现失败的问题；
- 修复了 `gettext` 的 `msgfmt` 查找，否则界面只剩英文，中文无法选择；
- 离屏渲染补上 `emission_factor`，使 `/plate/render` 返回真实预览图而不是纯黑。

## 特性

- **原生内置，无需插件**：GUI 进程内嵌 Boost.Beast HTTP/WebSocket 服务，默认监听 `127.0.0.1:13130`。
- **覆盖切片全流程**：29 条 `/api/v1/*` 路由，包含状态、配置、模型、对象变换、排布、切片、G-code、工程文件和渲染图。
- **零配置自动发现**：运行时写 `connection.json`，官方 `orcaslicer-mcp` 连接器可直接找到地址与 token。
- **事件推送**：`/api/v1/events` WebSocket 主动推送切片进度与配置变更，无需轮询。
- **中文界面可用**：随源码构建出 20 个语言包，中文不再是空目录。
- **安全默认值**：仅绑定本地回环，危险操作（脚本/G-code 编辑、删除工程文件、局域网访问）默认关闭。

## 安装

前置条件：Windows x64、CMake、Ninja、Visual Studio Build Tools 2026（MSVC 14.44）、Windows SDK 10.0.26100、Python 3。

```bash
# 1. 配置 MSVC 环境（路径按本机实际位置调整，可用 MSVC_ROOT_U / SDK_ROOT_W 等环境变量覆盖）
source toolchain/msvc_env.sh

# 2. 构建第三方依赖（约 60 个库）
cd deps/build && cmake . && ninja deps

# 3. 配置并编译主工程
cd ../build
cmake .. -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DBBL_RELEASE_TO_PUBLIC=1 -DSLIC3R_SENTRY=OFF \
  -DCMAKE_PREFIX_PATH=<deps>/build/OrcaSlicer_dep/usr/local \
  -DWIN10SDK_PATH="C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0"
ninja
```

产物：`build/src/snapmaker-orca.exe`。不要设置 `CMAKE_GENERATOR_INSTANCE`，它会通过 ExternalProject 污染所有子工程。

生成安装包：`bash toolchain/make_installer.sh`（需自备 NSIS 3.10 放到 `toolchain/nsis/nsis-3.10`）。

## 快速开始

1. 启动 `snapmaker-orca.exe`，在 **偏好设置 → Remote API (MCP)** 勾选 **Enable Remote API**。
2. 同一台机器上，在 Agent 的 MCP 配置里加入：

```json
{
  "mcpServers": {
    "orcaslicer": {
      "command": "uvx",
      "args": ["orcaslicer-mcp"]
    }
  }
}
```

3. 新开一个会话，让 Agent 调用 `get_status`。返回 `app: "Snapmaker Orca"` 即接通。

跨机器使用时，还需勾选 **Allow LAN access**、放行 TCP 13130 防火墙，并显式设置 `ORCA_API_URL` 与 `ORCA_API_TOKEN`（详见 [Remote API 说明](docs/REMOTE-API.md)）。

## 使用示例

```bash
# token 在偏好设置页可见；同机也可从 connection.json 读取
curl -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/status

# 改参数 → 切片 → 读结果
curl -X PUT -H "X-Api-Token: $TOKEN" -H 'Content-Type: application/json' \
  -d '{"support_on_build_plate_only":"0"}' http://127.0.0.1:13130/api/v1/config
curl -X POST -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/slice
curl -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/slice/status
```

典型 Agent 说法：「加载这个模型，用 0.2mm 层高切一下，告诉我用了多少料、多长时间，并渲染一张预览图。」

## 已知边界

- 服务端是明文 HTTP，局域网模式下 token 是唯一防线；用完建议点 Regenerate。
- Elegoo printer-slot 相关接口在此分支返回 `{"supported": false}`。
- 安装包未做代码签名，首次运行会被 SmartScreen 提示。
- `toolchain/msvc_env.sh` 的默认值来自本机，换机器时用环境变量覆盖。

## 文档

- [Remote API 与 MCP 接入说明](docs/REMOTE-API.md)
- [变更记录](CHANGELOG.md)
- [贡献指南](CONTRIBUTING.md)
- [安全策略](SECURITY.md)
- [致谢与上游来源](NOTICE.md)

## 贡献

欢迎 Issue 与 Pull Request，请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。提交采用约定式提交（`feat:` / `fix:` / `docs:` / `chore:`）。

## 许可证

本项目是 Snapmaker Orca 2.4.2 的衍生作品，沿用上游的 **GNU Affero General Public License v3.0**，详见 [LICENSE.txt](LICENSE.txt)。

## 致谢

感谢 [Snapmaker](https://www.snapmaker.com/)、[OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) 团队，以及 [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) `v2.4.2-mcp.15` 分支提供的 Remote API 实现和 [MaxEllis/orcaslicer-mcp](https://github.com/MaxEllis/orcaslicer-mcp) 提供的 MCP 连接器。详见 [NOTICE.md](NOTICE.md)。
