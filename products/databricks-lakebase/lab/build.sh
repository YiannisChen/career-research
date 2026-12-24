#!/usr/bin/env bash
# 拉取固定版本的 neon 并构建（只编 Postgres 17 扩展）。4 核机器约 25 分钟。
set -euo pipefail
LAB=${LAB:-/tmp/lakebase-lab}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$LAB" && cd "$LAB"
[ -d neon ] || git clone https://github.com/neondatabase/neon.git
cd neon
git checkout -q fa504217c61bbcaf5c512d75830564541f917f8f
git submodule update --init --depth 1 vendor/postgres-v{14,15,16,17}
# 没有 IPv6 的沙箱里 compute_ctl 绑定 [::] 会失败，只在这种机器上打补丁
if [ ! -e /proc/net/if_inet6 ] && ! git apply --reverse --check "$HERE/neon-ipv4.patch" 2>/dev/null; then
  git apply "$HERE/neon-ipv4.patch"
fi
export BUILD_TYPE=release
make -s -j"$(nproc)" POSTGRES_VERSIONS=v17 postgres-install neon-pg-ext-v17 walproposer-lib
make -s -j"$(nproc)" postgres-headers-install   # postgres_ffi 编译需要 v14–v16 头文件
cargo build --release --bin pageserver --bin safekeeper --bin storage_broker \
  --bin storage_controller --bin neon_local --bin compute_ctl --bin endpoint_storage --bin pagectl
