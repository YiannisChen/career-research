# 误删数据，从删除前的 LSN 开分支找回
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
psql -qc "drop table if exists orders" -c "create table orders(id int primary key, note text)" \
     -c "insert into orders select g, 'paid' from generate_series(1,1000) g"
lsn=$(psql -Atc "select pg_current_wal_flush_lsn()")
echo "删除前 LSN = $lsn"
psql -qc "delete from orders"
psql -Atc "select '事故后 main 行数 ' || count(*) from orders"
sleep 5
neon_local timeline branch --branch-name rescue --ancestor-branch-name main --ancestor-start-lsn "$lsn" >/dev/null
neon_local endpoint stop main >/dev/null
neon_local endpoint create rescue --branch-name rescue --pg-port 5462 >/dev/null
neon_local endpoint start rescue >/dev/null 2>&1
psql -Atc "select 'rescue 分支行数 ' || count(*) from orders"
neon_local endpoint stop rescue >/dev/null; neon_local endpoint start main >/dev/null 2>&1
psql -Atc "select 'main 行数不变 ' || count(*) from orders"
