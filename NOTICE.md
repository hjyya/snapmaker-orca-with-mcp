# Credits and upstream sources / 致谢与上游来源

This project is a **derivative work** of Snapmaker Orca 2.4.2 and is distributed under the same GNU Affero General Public License v3.0.

本项目是 **Snapmaker Orca 2.4.2 的衍生作品**，沿用同样的 GNU Affero General Public License v3.0。

## Upstream projects / 上游项目

本项目基于三个不同的上游，MCP 部分明确来自 **MaxEllis/OrcaSlicer 的 `v2.4.2-mcp.15` 分支**：

This project builds on three distinct upstreams. The MCP functionality specifically comes from the **`v2.4.2-mcp.15` branch of MaxEllis/OrcaSlicer**:

| Project | Role | Source |
|---|---|---|
| OrcaSlicer | 更上游的切片器主仓库 / ancestor of the slicer codebase | https://github.com/OrcaSlicer/OrcaSlicer |
| Snapmaker Orca | 本项目的直接基线（2.4.2）/ direct baseline of this fork | https://github.com/Snapmaker/OrcaSlicer |
| OrcaSlicer MCP `v2.4.2-mcp.15` | **MCP Remote API 服务端与控制器来源** / source of the embedded Remote API server and controller | https://github.com/MaxEllis/OrcaSlicer |
| `orcaslicer-mcp` | 独立的 MCP stdio 连接器（不在本仓库内）/ separate MCP stdio connector (not bundled here) | https://github.com/MaxEllis/orcaslicer-mcp · https://pypi.org/project/orcaslicer-mcp/ |

`OrcaSlicer/OrcaSlicer` 是原 `SoftFever/OrcaSlicer` 仓库迁移后的组织地址；上游 README 中保留的历史链接仍指向 `SoftFever`，此处统一使用现地址。
`OrcaSlicer/OrcaSlicer` is the current organization URL after the migration from `SoftFever/OrcaSlicer`; historical links inside the preserved upstream README still point to `SoftFever`.

## Changes made in this fork / 本分支的改动

1. Ported the upstream Remote API module into `src/slic3r/GUI/RemoteAPI/` and adapted it to this fork's APIs.
2. Added a `connection.json` discovery shim so the official connector can locate a `Snapmaker_Orca` data directory.
3. Fixed the `msgfmt` lookup in CMake so translations are compiled.
4. Added offscreen plate/G-code rendering with correct lighting.
5. Fixed dependency-build and per-role slice-time issues described in [CHANGELOG.md](CHANGELOG.md).

The original upstream README is preserved at [docs/README.upstream.md](docs/README.upstream.md).
