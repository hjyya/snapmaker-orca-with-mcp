# Remote API / MCP 接入说明

## 架构 / Architecture

```
Agent (MCP client)
   │  stdio JSON-RPC
   ▼
orcaslicer-mcp  (独立 Python 包，不在本仓库内)
   │  HTTP + X-Api-Token
   ▼
snapmaker-orca.exe ── RemoteAPIServer (Boost.Beast, 127.0.0.1:13130)
   │
   ├─ RemoteAPIController  (29 条 /api/v1/* 路由)
   ├─ RemoteAPIConfig      (token / 开关 / 自动发现)
   └─ Plater / GLCanvas3D  (切片、工程、离屏渲染)
```

程序本身只说 HTTP/WebSocket；MCP 协议由外部 `orcaslicer-mcp` 进程提供。因此任何能发 HTTP 的 Agent 或脚本都可以直接驱动，不必安装连接器。

## 能力 / Capabilities

`get_status` 报告 17 项能力：`status`、`config`、`slice`、`events`、`model`、`preset`、`gcode`、`objects`、`arrange`、`orient`、`object_config`、`slice_breakdown`、`plate_render`、`sensitive_key_policy`、`plates`、`printer_slots`、`project`。

常用路由：

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/api/v1/status` | 版本、当前预设、对象、盘数 |
| GET/PUT | `/api/v1/config` | 读取/修改打印参数 |
| POST | `/api/v1/slice` | 异步触发切片（202） |
| GET | `/api/v1/slice/status` | 进度、耗时、用料、分角色统计 |
| GET | `/api/v1/gcode` | 下载 G-code |
| GET | `/api/v1/plate/render?view=editor\|preview&angle=iso` | 渲染 PNG |
| WS | `/api/v1/events` | 切片进度与配置变更推送 |

MCP 连接器在 `orcaslicer-mcp 0.1.29` 中暴露 70 个工具，例如 `get_status`、`set_config`、`slice_and_wait`、`get_slice_breakdown`、`render_plate`、`load_model`、`open_project`、`compare_slices`。

## 同机接入 / Same-host setup

程序启动后写：

```
%APPDATA%\OrcaSlicer\orca_plugins\plugin_data\snapmaker_orca_remote_api\connection.json
```

内容包含 `url` 与 `token`。连接器自动读取它，所以配置里不需要填 token：

```json
{"mcpServers":{"orcaslicer":{"command":"uvx","args":["orcaslicer-mcp"]}}}
```

新开会话后调用 `get_status` 验证。注意当前会话已加载的工具列表不会自动刷新。

## 跨机接入 / Remote-host setup

1. 偏好设置 → Remote API：勾选 **Enable Remote API** 和 **Allow LAN access**，抄下端口与 token。
2. 放行防火墙：

```
netsh advfirewall firewall add rule name="Snapmaker Orca Remote API" dir=in action=allow program="C:\Program Files\Snapmaker_Orca\snapmaker-orca.exe" protocol=TCP localport=13130
```

3. Agent 侧显式指定：

```json
{
  "mcpServers": {
    "orcaslicer": {
      "command": "uvx",
      "args": ["orcaslicer-mcp"],
      "env": {
        "ORCA_API_URL": "http://192.168.1.50:13130",
        "ORCA_API_TOKEN": "<token from Preferences>",
        "ORCA_API_TIMEOUT": "120"
      }
    }
  }
}
```

自动发现只在同机生效，跨机必须同时提供 URL 和 token。

## 排障 / Troubleshooting

| 现象 | 原因 |
|---|---|
| `ORCA_API_TOKEN is not set...` | 程序未开或 Remote API 未启用；跨机则缺环境变量 |
| `401 unauthorized` | token 抄错或已 Regenerate |
| 连接被拒 / 超时 | 未开 LAN 访问或防火墙未放行 |
| 工具数量不对 | 旧会话缓存，请新开会话 |
| 界面只有英文 | 构建时 `msgfmt` 未找到，`.mo` 未生成 |

## 安全 / Security

明文 HTTP，无 TLS。LAN 模式下同网段任何设备拿到 token 即可读写配置并触发切片。危险开关默认关闭，演示结束建议点 **Regenerate**。
