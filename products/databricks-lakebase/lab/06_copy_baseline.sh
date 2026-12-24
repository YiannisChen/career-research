# 对照：普通 Postgres 用整库拷贝做“分支”（unix socket，不占 TCP 端口）
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
B=${PGBIN:-/usr/lib/postgresql/16/bin}; unset LD_LIBRARY_PATH
export PGHOST=$LAB/run/pg16sock PGUSER=$(whoami); rm -rf pg16 pg16copy pg16sock; mkdir pg16sock
[ -x "$B/initdb" ] || { echo "找不到 $B/initdb，请用 PGBIN=<PostgreSQL 的 bin 目录> ./run.sh 06_copy_baseline.sh"; exit 1; }
echo "使用 $($B/postgres --version)（$B）"
$B/initdb -D pg16 >/dev/null
$B/pg_ctl -D pg16 -l pg16.log -o "-p 5462 -k $PGHOST -c listen_addresses=''" -w start >/dev/null
for scale in 10 100; do
  $B/psql -qc "create database s$scale"; $B/pgbench -i -q -s $scale s$scale >/dev/null 2>&1
  t0=$(date +%s%N); $B/pg_basebackup -D pg16copy -c fast; t1=$(date +%s%N)
  echo "scale $scale（累计集群 $(du -sm pg16 | cut -f1) MB）: pg_basebackup 拷贝 $(( (t1-t0)/1000000 )) ms，副本 $(du -sm pg16copy | cut -f1) MB"
  rm -rf pg16copy
done
$B/pg_ctl -D pg16 -w stop >/dev/null
