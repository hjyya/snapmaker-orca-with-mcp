# Changelog

All notable changes to this fork are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/) and versions follow [Semantic Versioning](https://semver.org/).

## [2.4.2-mcp.2] - 2026-12-04

### Changed

- Repository renamed from `snapmaker-orca-mcp` to `snapmaker-orca-with-mcp`.
- Both READMEs and `NOTICE.md` now explicitly credit the three upstreams: `OrcaSlicer/OrcaSlicer`, `Snapmaker/OrcaSlicer`, and the MCP source `MaxEllis/OrcaSlicer` branch `v2.4.2-mcp.15`. The separate MCP client `MaxEllis/orcaslicer-mcp` is declared as an external component.
- Rebuilt the Windows NSIS installer from the current sources so the published binary contains the per-role slice-time fix, and attached it to the GitHub Release.

## [2.4.2-mcp.1] - 2026-12-02

### Added

- Embedded `RemoteAPIServer` (Boost.Beast HTTP + WebSocket) inside the Snapmaker Orca GUI process: 29 `/api/v1/*` routes and `/api/v1/events`, default `127.0.0.1:13130`.
- `RemoteAPIConfig` with persistent token, enable/port/LAN/safety switches and a discovery file writer for `connection.json`.
- `RemoteAPIController` ported from upstream `v2.4.2-mcp.15`, adapted to this fork's C++ APIs.
- Preferences page **Remote API (MCP)** with token display and regeneration.
- Offscreen plate/G-code thumbnail rendering used by `/plate/render`.
- Bilingual README, Remote API guide and build scripts in `toolchain/`.

### Fixed

- `msgfmt` discovery so all 20 translation bundles are built; the Chinese UI is selectable again.
- Fork API drift: version header, camera view angles, preset selection, G-code preview reload, extrusion-role/time structures and extruder count inference.
- Dependency build failures on Ninja: removed the synthetic `CMAKE_GENERATOR_INSTANCE` from `OpenSSL.cmake` that leaked into every ExternalProject child.
- Per-role slice times were nonsense (e.g. `1.1e11` s for `inner_wall`) because `MoveVertex::time` is not populated on the preview move list; read `print_statistics.modes[0].roles_times` instead.

### Changed

- Elegoo printer-slot endpoints are explicit stubs returning `{"supported": false}`, since those features do not exist in this fork.

[2.4.2-mcp.2]: https://github.com/hjyya/snapmaker-orca-with-mcp/releases/tag/v2.4.2-mcp.2
[2.4.2-mcp.1]: https://github.com/hjyya/snapmaker-orca-with-mcp/releases/tag/v2.4.2-mcp.1
