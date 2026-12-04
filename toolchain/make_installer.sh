#!/usr/bin/env bash
# 生成可分发的 Windows 安装包（NSIS）+ 便携版 ZIP。
#
# 前置：deps 已构建、主工程已编译（build/ 里有 snapmaker-orca.exe）。
# 用法：
#   bash toolchain/make_installer.sh          # 仅安装包（NSIS）
#   bash toolchain/make_installer.sh zip      # 安装包 + 便携 zip
#
# 说明：
#   - 本机没有装 NSIS，脚本用 toolchain/nsis/nsis-3.10 便携版（makensis 3.10）。
#   - 先用 stage_connect_bundle.py 把 snapmaker_control CLI 和 flutter_web 放到
#     resources/ 下，否则装出来的「设备」页会回落成 missing_connection.html。
#   - cpack 自己会重新跑一遍 install 到 _CPack_Packages，所以 build/Snapmaker_Orca
#     只是顺手刷新的参考目录，不参与打包。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT"
BUILD="$SRC/build"
NSIS_DIR="$ROOT/toolchain/nsis/nsis-3.10"
WANT_ZIP="${1:-}"

[ -x "$NSIS_DIR/makensis.exe" ] || { echo "缺少 makensis: $NSIS_DIR/makensis.exe" >&2; exit 1; }
[ -f "$BUILD/src/snapmaker-orca.exe" ] || { echo "还没编译: $BUILD/src/snapmaker-orca.exe" >&2; exit 1; }

export PATH="$NSIS_DIR:$PATH"
export NSISDIR="$NSIS_DIR"

echo "==> [1/3] 准备 connect bundle（缓存命中则秒过）"
# Set SKIP_CONNECT_BUNDLE=1 when resources/ is already staged (e.g. the staging
# script would delete and re-create hundreds of files in a protected workspace).
if [ "${SKIP_CONNECT_BUNDLE:-0}" = "1" ]; then
    echo "SKIP_CONNECT_BUNDLE=1: using already staged resources/"
else
    python "$SRC/scripts/packaging/stage_connect_bundle.py" \
        --lock "$SRC/.github/connect-bundle.lock.json" \
        --platform windows-x64 \
        --resources-dir "$SRC/resources"
fi

echo "==> [2/3] 刷新暂存目录 build/Snapmaker_Orca"
cd "$BUILD"
cmake --install . > /dev/null

echo "==> [3/3] 生成 NSIS 安装包"
cpack -G NSIS

if [ "$WANT_ZIP" = "zip" ]; then
    echo "==> 额外生成便携 zip"
    cpack -G ZIP
fi

echo
echo "产物："
ls -lh "$BUILD"/Snapmaker_Orca_Windows_Installer_*.exe "$BUILD"/*.sha256 2>/dev/null
[ "$WANT_ZIP" = "zip" ] && ls -lh "$BUILD"/*.zip 2>/dev/null
echo
echo "提示：包未做代码签名，首次运行会被 SmartScreen 拦一下；安装需要管理员权限。"
