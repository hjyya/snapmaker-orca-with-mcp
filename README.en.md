# Snapmaker Orca with MCP

> A downstream fork of **Snapmaker Orca 2.4.2** with the Remote API from [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) `v2.4.2-mcp.15` built in. AI agents can inspect the plate, change settings, slice, download G-code and render previews directly — no screenshots or manual clicking required.

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE.txt)
[![Version](https://img.shields.io/badge/version-2.4.2--mcp.2-green.svg)](CHANGELOG.md)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64-lightgrey.svg)](README.en.md)

[中文 README](README.md) · [Upstream README](docs/README.upstream.md) · [Remote API guide](docs/REMOTE-API.md) · [Download installer / Releases](https://github.com/hjyya/snapmaker-orca-with-mcp/releases)

## Upstream projects (important)

Three different upstreams are involved. Please do not confuse them:

| Upstream | Role | Source |
|---|---|---|
| [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) | Main OrcaSlicer repository, ancestor of Snapmaker Orca | https://github.com/OrcaSlicer/OrcaSlicer |
| [Snapmaker/OrcaSlicer](https://github.com/Snapmaker/OrcaSlicer) | Direct baseline of this fork: Snapmaker Orca 2.4.2 | https://github.com/Snapmaker/OrcaSlicer |
| [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) | **Source of the MCP Remote API**: branch `v2.4.2-mcp.15` | https://github.com/MaxEllis/OrcaSlicer |

The MCP client connector is a separate project, [MaxEllis/orcaslicer-mcp](https://github.com/MaxEllis/orcaslicer-mcp) (PyPI package `orcaslicer-mcp`). It is **not bundled in this repository** — this repo only ships the server side. See [NOTICE.md](NOTICE.md).

## Why this fork exists

Snapmaker Orca is a fork of [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) via [Snapmaker/OrcaSlicer](https://github.com/Snapmaker/OrcaSlicer), but it ships with neither a Remote API nor a plugin system. [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) `v2.4.2-mcp.15` already has a Remote API, yet its source cannot be dropped into Snapmaker Orca: the two forks have drifted apart at the C++ API level. The practical consequence is that agents can only drive the slicer through screenshots and fragile UI automation.

This project ports that Remote API **into the Snapmaker Orca GUI process** as an embedded HTTP/WebSocket server — not as a plugin:

- `RemoteAPIServer.cpp/.hpp` are byte-identical to upstream, so protocol behaviour does not drift;
- fork-specific API differences are adapted: `libslic3r_version.h`, `Camera::ViewAngleType`, `Tab::select_preset`, `Plater::reload_print`, `MoveVertex::time`, extruder-count inference and more;
- a discovery shim writes `connection.json` where the official connector looks, working around this fork's `Snapmaker_Orca` data directory name;
- `msgfmt` discovery is fixed so the Chinese UI is actually built instead of falling back to English;
- offscreen rendering sets `emission_factor` so `/plate/render` returns a real image instead of a black frame.

## Features

- **Native, no plugin required.** Boost.Beast HTTP/WebSocket server inside the GUI, listening on `127.0.0.1:13130` by default.
- **Full slicing lifecycle.** 29 `/api/v1/*` routes covering status, config, model, object transforms, arrangement, slicing, G-code, projects and plate rendering.
- **Zero-config discovery.** A `connection.json` written at runtime lets the official `orcaslicer-mcp` connector find the address and token automatically.
- **Event push.** `/api/v1/events` streams slicing progress and config changes over WebSocket, so polling is optional.
- **Working Chinese UI.** All 20 translation bundles are compiled during the build.
- **Safe defaults.** Loopback binding only; script/G-code edits, project file deletion and LAN access are off by default.

## Installation

Prerequisites: Windows x64, CMake, Ninja, Visual Studio Build Tools 2026 (MSVC 14.44), Windows SDK 10.0.26100, Python 3.

```bash
# 1. Set up the MSVC environment (override MSVC_ROOT_U / SDK_ROOT_W etc. for your machine)
source toolchain/msvc_env.sh

# 2. Build third-party dependencies (~60 libraries)
cd deps/build && cmake . && ninja deps

# 3. Configure and build the application
cd ../build
cmake .. -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DBBL_RELEASE_TO_PUBLIC=1 -DSLIC3R_SENTRY=OFF \
  -DCMAKE_PREFIX_PATH=<deps>/build/OrcaSlicer_dep/usr/local \
  -DWIN10SDK_PATH="C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0"
ninja
```

Output: `build/src/snapmaker-orca.exe`. Never set `CMAKE_GENERATOR_INSTANCE` — it leaks into every ExternalProject child through `include()` scope.

To produce an installer: `bash toolchain/make_installer.sh` (requires NSIS 3.10 at `toolchain/nsis/nsis-3.10`).

## Quick start

1. Launch `snapmaker-orca.exe` and enable **Preferences → Remote API (MCP) → Enable Remote API**.
2. Add this to your agent's MCP configuration on the same machine:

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

3. Open a **new** agent session and call `get_status`. A response containing `app: "Snapmaker Orca"` means it is connected.

For a different machine, also enable **Allow LAN access**, allow TCP 13130 through the firewall, and set `ORCA_API_URL` / `ORCA_API_TOKEN` explicitly (see the [Remote API guide](docs/REMOTE-API.md)).

## Examples

```bash
# The token is shown in Preferences, or can be read from connection.json on the same host
curl -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/status

# Change a setting, slice, then read the result
curl -X PUT -H "X-Api-Token: $TOKEN" -H 'Content-Type: application/json' \
  -d '{"support_on_build_plate_only":"0"}' http://127.0.0.1:13130/api/v1/config
curl -X POST -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/slice
curl -H "X-Api-Token: $TOKEN" http://127.0.0.1:13130/api/v1/slice/status
```

A typical agent request: "Load this model, slice it at 0.2 mm layer height, tell me the filament weight and print time, and render me a preview."

## Known boundaries

- The server is plain HTTP; in LAN mode the token is the only defence. Use **Regenerate** when you are done sharing.
- Elegoo printer-slot endpoints return `{"supported": false}` in this fork.
- Installers are unsigned, so SmartScreen will warn on first run.
- Defaults in `toolchain/msvc_env.sh` come from one machine; override them with environment variables elsewhere.

## Documentation

- [Remote API and MCP setup](docs/REMOTE-API.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Credits and upstream sources](NOTICE.md)

## Contributing

Issues and pull requests are welcome; please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Commits follow Conventional Commits (`feat:` / `fix:` / `docs:` / `chore:`).

## License

This project is a derivative of Snapmaker Orca 2.4.2 and keeps its upstream **GNU Affero General Public License v3.0**. See [LICENSE.txt](LICENSE.txt).

## Credits

Thanks to [Snapmaker](https://www.snapmaker.com/), the [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) team, [MaxEllis/OrcaSlicer](https://github.com/MaxEllis/OrcaSlicer) `v2.4.2-mcp.15` for the Remote API implementation, and [MaxEllis/orcaslicer-mcp](https://github.com/MaxEllis/orcaslicer-mcp) for the MCP connector. See [NOTICE.md](NOTICE.md).
