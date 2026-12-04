# Credits and upstream sources / 致谢与上游来源

This project is a **derivative work** of Snapmaker Orca 2.4.2 and is distributed under the same GNU Affero General Public License v3.0.

本项目是 **Snapmaker Orca 2.4.2 的衍生作品**，沿用同样的 GNU Affero General Public License v3.0。

## Upstream projects / 上游项目

| Project | Role | Source |
|---|---|---|
| Snapmaker Orca | Base application and fork this project builds on | https://github.com/Snapmaker/OrcaSlicer |
| OrcaSlicer | Original slicer codebase | https://github.com/SoftFever/OrcaSlicer |
| OrcaSlicer MCP (`v2.4.2-mcp.15`) | Source of the Remote API server, controller and MCP tool semantics | https://github.com/MaxEllis/OrcaSlicer |
| `orcaslicer-mcp` | Separate MCP stdio connector (not bundled in this repository) | https://pypi.org/project/orcaslicer-mcp/ |

## Changes made in this fork / 本分支的改动

1. Ported the upstream Remote API module into `src/slic3r/GUI/RemoteAPI/` and adapted it to this fork's APIs.
2. Added a `connection.json` discovery shim so the official connector can locate a `Snapmaker_Orca` data directory.
3. Fixed the `msgfmt` lookup in CMake so translations are compiled.
4. Added offscreen plate/G-code rendering with correct lighting.
5. Fixed dependency-build and per-role slice-time issues described in [CHANGELOG.md](CHANGELOG.md).

The original upstream README is preserved at [docs/README.upstream.md](docs/README.upstream.md).
