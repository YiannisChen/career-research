# 启动：1 pageserver + 3 safekeeper + 1 个 compute（端口 5462）
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
neon_local stop >/dev/null 2>&1; rm -rf .neon
neon_local init --config "$LAB/run/lab/neon.toml" >/dev/null 2>&1
neon_local start >/dev/null
neon_local tenant create --set-default >/dev/null
neon_local endpoint create main --pg-port 5462 >/dev/null
neon_local endpoint start main >/dev/null
psql -Atc "select split_part(version(),' ',2)" -c "show neon.safekeepers" -c "show full_page_writes" -c "show shared_buffers"
grep -o 'basebackup_ms: [0-9]*, basebackup_bytes: [0-9]*, start_postgres_ms: [0-9]*, config_ms: [0-9]*, total_startup_ms: [0-9]*' "$NEON_REPO_DIR/endpoints/main/compute.log" | tail -1
for i in 1 2 3; do
  neon_local endpoint stop main >/dev/null
  t0=$(date +%s%N); neon_local endpoint start main >/dev/null 2>&1; psql -Atc "select 1" >/dev/null; t1=$(date +%s%N)
  echo "restart $i: stop 后到第一条查询返回 $(( (t1-t0)/1000000 )) ms"
done
