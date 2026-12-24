#!/usr/bin/env bash
# 轻量路线：只用普通 PostgreSQL 理解 Lakebase 要解决的问题（macOS 和 Linux，兼容 bash 3.2）。
# 用法: ./lite.sh start | wal | copy | pitr | quorum | stop
# 二进制目录: PGBIN 优先，否则依次找 Homebrew、Debian/Ubuntu、pg_config。
set -eu
export LC_ALL=C
D=${LITE_DIR:-/tmp/pglite-lab}
find_bin() {
  if [ -n "${PGBIN:-}" ]; then echo "$PGBIN"; return; fi
  if command -v brew >/dev/null 2>&1; then
    for v in 17 16; do p=$(brew --prefix postgresql@$v 2>/dev/null || true); [ -x "$p/bin/initdb" ] && { echo "$p/bin"; return; }; done
  fi
  for v in 17 16; do [ -x /usr/lib/postgresql/$v/bin/initdb ] && { echo /usr/lib/postgresql/$v/bin; return; }; done
  command -v pg_config >/dev/null 2>&1 && pg_config --bindir
}
B=$(find_bin || true)
[ -x "$B/initdb" ] || { echo "找不到 initdb。macOS: brew install postgresql@17；或设置 PGBIN"; exit 1; }
[ "$(id -u)" != 0 ] || { echo "请用非 root 用户运行"; exit 1; }

export PGHOST=$D PGPORT=5470 PGDATABASE=postgres PGUSER=$(whoami)
q() { "$B/psql" -X -Atq -v ON_ERROR_STOP=1 "$@"; }
ms() { perl -MTime::HiRes=time -e 'printf "%d\n", time()*1000'; }
start_node() { "$B/pg_ctl" -D "$D/$1" -l "$D/$1.log" -o "-p $2 -k $D -c listen_addresses=''" -w start >/dev/null; }
stop_node() { [ -f "$D/$1/postmaster.pid" ] && "$B/pg_ctl" -D "$D/$1" -m fast -w stop >/dev/null || true; }
stop_all() { for n in restore s1 s2 primary; do stop_node $n; done; }
need_primary() { q -c "select 1" >/dev/null 2>&1 || { echo "先运行 ./lite.sh start"; exit 1; }; }

case "${1:-}" in
start)
  stop_all; rm -rf "$D"; mkdir -p "$D/archive"; chmod 700 "$D"
  "$B/initdb" -D "$D/primary" --auth=trust -E UTF8 >/dev/null
  cat >> "$D/primary/postgresql.conf" <<CONF
wal_level = replica
archive_mode = on
archive_command = 'cp %p $D/archive/%f'
CONF
  start_node primary 5470
  echo "使用 $($B/postgres --version)（$B）"
  ;;
wal)
  need_primary
  q -c "drop table if exists t" -c "create table t(id int primary key, note text)"
  before=$(q -c "select pg_current_wal_lsn()")
  q -c "insert into t select g, repeat('x', 100) from generate_series(1,10000) g"
  after=$(q -c "select pg_current_wal_lsn()")
  echo "插入前 LSN $before，插入后 $after"
  q -c "select '写了 ' || pg_size_pretty(pg_wal_lsn_diff('$after','$before')) || ' WAL；表文件 ' || pg_size_pretty(pg_relation_size('t'))"
  ;;
copy)
  need_primary
  for n in 200000 2000000; do
    q -c "drop table if exists big" -c "create table big as select g id, repeat('x',100) pad from generate_series(1,$n) g" -c "checkpoint"
    rm -rf "$D/copy"; t0=$(ms); "$B/pg_basebackup" -D "$D/copy" -c fast; t1=$(ms)
    echo "$n 行：整库拷贝 $((t1-t0)) ms，副本 $(du -sm "$D/copy" | cut -f1) MB"
  done
  rm -rf "$D/copy"; q -c "drop table big"
  ;;
pitr)
  need_primary; stop_node restore; rm -rf "$D/restore"
  q -c "drop table if exists orders" -c "create table orders(id int primary key)"
  "$B/pg_basebackup" -D "$D/restore" -c fast
  q -c "insert into orders select generate_series(1,1000)"
  lsn=$(q -c "select pg_current_wal_insert_lsn()")
  echo "删除前 LSN = $lsn"
  q -c "delete from orders"
  seg=$(q -c "select pg_walfile_name(pg_current_wal_lsn())"); q -c "select pg_switch_wal()" >/dev/null
  i=0; until [ -f "$D/archive/$seg" ]; do i=$((i+1)); [ $i -lt 100 ] || { echo "WAL 归档超时，看 $D/primary.log"; exit 1; }; sleep 0.2; done
  cat >> "$D/restore/postgresql.conf" <<CONF
archive_mode = off
restore_command = 'cp $D/archive/%f %p'
recovery_target_lsn = '$lsn'
recovery_target_action = 'promote'
CONF
  touch "$D/restore/recovery.signal"
  t0=$(ms); start_node restore 5471
  i=0; until [ "$(q -p 5471 -c 'select pg_is_in_recovery()' 2>/dev/null)" = f ]; do i=$((i+1)); [ $i -lt 100 ] || { echo "恢复超时，看 $D/restore.log"; exit 1; }; sleep 0.2; done
  t1=$(ms)
  echo "恢复实例启动并完成回放 $((t1-t0)) ms"
  echo "主库行数 $(q -c 'select count(*) from orders')，恢复实例行数 $(q -p 5471 -c 'select count(*) from orders')"
  stop_node restore
  ;;
quorum)
  need_primary
  q -c "alter system reset synchronous_standby_names" -c "select pg_reload_conf()" >/dev/null
  for s in "s1 5472" "s2 5473"; do
    set -- $s; stop_node $1; rm -rf "$D/$1"
    "$B/pg_basebackup" -D "$D/$1" -c fast
    echo "primary_conninfo = 'host=$D port=5470 user=$PGUSER application_name=$1'" >> "$D/$1/postgresql.conf"
    echo "archive_mode = off" >> "$D/$1/postgresql.conf"
    touch "$D/$1/standby.signal"; start_node $1 $2
  done
  # 三个节点里要两个落盘：主库自己加任意一个备库
  q -c "alter system set synchronous_standby_names = 'ANY 1 (s1, s2)'" -c "select pg_reload_conf()" >/dev/null
  sleep 1
  q -c "drop table if exists k" -c "create table k(id int primary key)"
  ins() {
    t0=$(ms); q -c "insert into k values ($1)" >/dev/null 2>&1 & p=$!
    i=0; while kill -0 $p 2>/dev/null && [ $i -lt 50 ]; do sleep 0.1; i=$((i+1)); done
    if kill -0 $p 2>/dev/null; then kill $p; wait $p 2>/dev/null || true; echo "insert $1: 5 秒未返回，客户端放弃"
    else wait $p; echo "insert $1: 成功，$(($(ms)-t0)) ms"; fi
  }
  ins 1
  stop_node s1; echo "--- 停掉 s1"; ins 2
  stop_node s2; echo "--- 再停 s2"; ins 3
  echo "客户端放弃后可见行: $(q -c "select string_agg(id::text, ',' order by id) from k")"
  q -c "select '还在等的后端: ' || wait_event || ' | ' || query from pg_stat_activity where query like 'insert into k%' and state = 'active'"
  start_node s1 5472; echo "--- 恢复 s1"; sleep 3
  echo "恢复后可见行: $(q -c "select string_agg(id::text, ',' order by id) from k")"
  start_node s2 5473
  q -c "alter system reset synchronous_standby_names" -c "select pg_reload_conf()" >/dev/null
  stop_node s1; stop_node s2
  ;;
stop)
  stop_all; rm -rf "$D"; echo "已停止并删除 $D"
  ;;
*)
  echo "用法: $0 start|wal|copy|pitr|quorum|stop"; exit 1
  ;;
esac
