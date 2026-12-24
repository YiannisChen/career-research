# 分支耗时是否随数据量变化
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
size() { du -sm "$NEON_REPO_DIR/pageserver_1/tenants" | cut -f1; }
for scale in 10 100; do
  psql -qc "drop database if exists s$scale" -c "create database s$scale"
  pgbench -i -q -s $scale s$scale >/dev/null 2>&1
  psql -Atc "select 'scale $scale 逻辑大小 ' || pg_size_pretty(pg_database_size('s$scale'))"
  sleep 20   # 等 pageserver 追上 WAL
  before=$(size)
  t0=$(date +%s%N); neon_local timeline branch --branch-name dev$scale --ancestor-branch-name main >/dev/null; t1=$(date +%s%N)
  echo "创建分支 $(( (t1-t0)/1000000 )) ms；pageserver 磁盘 ${before} MB -> $(size) MB"
done
# 在分支上写，回到 main 检查隔离
neon_local endpoint stop main >/dev/null
neon_local endpoint create dev --branch-name dev100 --pg-port 5462 >/dev/null
t0=$(date +%s%N); neon_local endpoint start dev >/dev/null 2>&1; psql -Atc "select 1" >/dev/null; t1=$(date +%s%N)
echo "启动分支 compute 并完成首个查询 $(( (t1-t0)/1000000 )) ms"
psql -d s100 -Atc "select 'dev 分支账户数 ' || count(*) from pgbench_accounts"
psql -d s100 -qc "delete from pgbench_accounts where aid <= 1000000"
psql -d s100 -Atc "select 'dev 分支删除后 ' || count(*) from pgbench_accounts"
neon_local endpoint stop dev >/dev/null; neon_local endpoint start main >/dev/null 2>&1
psql -d s100 -Atc "select 'main 仍是 ' || count(*) from pgbench_accounts"
neon_local timeline list
