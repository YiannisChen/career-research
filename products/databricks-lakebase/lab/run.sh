#!/usr/bin/env bash
# 用法: ./run.sh 01_start.sh   （脚本先复制到 $LAB/run/lab；Postgres 不能用 root 跑）
set -e
LAB=${LAB:-/tmp/lakebase-lab}; HERE=$(cd "$(dirname "$0")" && pwd)
[ "$(id -u)" != 0 ] || { echo "请用非 root 用户运行"; exit 1; }
mkdir -p "$LAB/run/lab"
[ "$HERE" -ef "$LAB/run/lab" ] || cp "$HERE"/*.sh "$HERE/neon.toml" "$LAB/run/lab/"
# env -i 清掉调用方的环境，只传这里列出的变量
exec env -i HOME="$HOME" PATH="$PATH" LAB="$LAB" ${PGBIN:+PGBIN="$PGBIN"} bash "$LAB/run/lab/$1"
