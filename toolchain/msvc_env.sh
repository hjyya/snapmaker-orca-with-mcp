#!/usr/bin/env bash
# MSVC 环境（VS Build Tools 2026, MSVC 14.44 + Win SDK 10.0.26100）—— 相当于 vcvars64.bat
# 用法: source toolchain/msvc_env.sh
# PATH 用 unix 风格（Git Bash 需要），INCLUDE/LIB 用 Windows 风格（cl 需要）。

MSVC_VER="${MSVC_VER:-14.44.35207}"
MSVC_ROOT_U="${MSVC_ROOT_U:-/f/MVS/buildtools/VC/Tools/MSVC/${MSVC_VER}}"
SDK_VER="${SDK_VER:-10.0.26100.0}"
SDK_ROOT_U="${SDK_ROOT_U:-/c/Program Files (x86)/Windows Kits/10}"
NINJA_DIR_U="${NINJA_DIR_U:-/f/MVS/buildtools/Common7/IDE/CommonExtensions/Microsoft/CMake/Ninja}"
PERL_BIN_U="${PERL_BIN_U:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/perl/perl/bin}"

MSVC_ROOT_W="${MSVC_ROOT_W:-F:/MVS/buildtools/VC/Tools/MSVC/${MSVC_VER}}"
SDK_ROOT_W="${SDK_ROOT_W:-C:/Program Files (x86)/Windows Kits/10}"

export PATH="${MSVC_ROOT_U}/bin/Hostx64/x64:${NINJA_DIR_U}:${PERL_BIN_U}:${SDK_ROOT_U}/bin/${SDK_VER}/x64:${PATH}"
# OpenSSL 的 Configure 需要 perl（本机 VS 与 Git 都没带），用便携版并压掉 locale 告警
export PERL_BADLANG=0
export INCLUDE="${MSVC_ROOT_W}/include;${SDK_ROOT_W}/Include/${SDK_VER}/ucrt;${SDK_ROOT_W}/Include/${SDK_VER}/shared;${SDK_ROOT_W}/Include/${SDK_VER}/um;${SDK_ROOT_W}/Include/${SDK_VER}/winrt;${SDK_ROOT_W}/Include/${SDK_VER}/cppwinrt"
export LIB="${MSVC_ROOT_W}/lib/x64;${SDK_ROOT_W}/Lib/${SDK_VER}/ucrt/x64;${SDK_ROOT_W}/Lib/${SDK_VER}/um/x64"
# 阻止 Git Bash 把 /nologo、/MP 之类的 MSVC 开关当路径改写
export MSYS2_ARG_CONV_EXCL="*"
export WindowsSdkDir="${SDK_ROOT_W}/"
export WindowsSDKVersion="${SDK_VER}/"
export VCToolsVersion="${MSVC_VER}/"
