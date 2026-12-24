# 停掉所有进程；要清数据：rm -rf "$LAB"
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
neon_local stop >/dev/null 2>&1
sleep 2; pgrep -u "$(id -u)" -af 'neon|postgres|safekeeper|pageserver|storage_|endpoint_storage' | grep -v defunct | grep -v pgrep || echo "已全部停止"
