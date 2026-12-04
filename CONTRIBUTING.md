# Contributing / 贡献指南

Thanks for helping improve this fork. / 感谢参与改进本项目。

## Before you start / 开始前

- Read [README.md](README.md) and [Remote API guide](docs/REMOTE-API.md).
- This is an AGPL-3.0 project. Contributions are distributed under the same license.
- Please open an issue before large refactors so we can agree on scope.

## Development setup / 环境搭建

```bash
source toolchain/msvc_env.sh
cd deps/build && cmake . && ninja deps
cd ../build
cmake .. -G Ninja -DCMAKE_BUILD_TYPE=Release -DBBL_RELEASE_TO_PUBLIC=1 -DSLIC3R_SENTRY=OFF \
  -DCMAKE_PREFIX_PATH=<deps>/build/OrcaSlicer_dep/usr/local \
  -DWIN10SDK_PATH="C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0"
ninja
```

Do not set `CMAKE_GENERATOR_INSTANCE`: it is forwarded to ExternalProject children and breaks Ninja.

## Commit style / 提交规范

Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`.
Example: `fix(remote-api): read per-role times from roles_times`.

## Pull requests / PR 要求

- One logical change per PR; keep the diff focused.
- If you touch `RemoteAPIServer.*`, note that it is intentionally kept byte-identical to upstream `v2.4.2-mcp.15`.
- If you adapt more fork-specific APIs, add a short comment explaining the difference from upstream.
- Run at least `/api/v1/status`, `/api/v1/config`, `/api/v1/slice` and `/api/v1/plate/render` before submitting API changes.
- Update [CHANGELOG.md](CHANGELOG.md) for user-visible changes.

## Reporting bugs / 报告问题

Use the issue templates in `.github/ISSUE_TEMPLATE/`. Include the Orca version, OS/build toolchain, the exact command or MCP tool call, and the response body. Never paste real API tokens or private model files.
