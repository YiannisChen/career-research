# 三个 safekeeper：停一个、停两个会怎样
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
psql -qc "drop table if exists q" -c "create table q(id int primary key, at timestamptz default now())"
ins() { t0=$(date +%s%N); timeout 10 psql -Atqc "insert into q(id) values ($1)"; rc=$?; t1=$(date +%s%N); echo "insert $1: 退出码 $rc，$(( (t1-t0)/1000000 )) ms"; }
ins 1
neon_local safekeeper stop 1 >/dev/null; echo "--- 停掉 sk1"; ins 2
neon_local safekeeper stop 2 >/dev/null; echo "--- 再停 sk2"; ins 3
psql -Atc "select '客户端超时后可见行: ' || coalesce(string_agg(id::text, ',' order by id),'') from q"
psql -Atc "select pid || ' ' || state || ' ' || coalesce(wait_event,'') || ' | ' || query from pg_stat_activity where query like 'insert into q%'"
neon_local safekeeper start 1 >/dev/null; echo "--- 恢复 sk1"; sleep 5
psql -Atc "select '恢复后可见行: ' || string_agg(id::text, ',' order by id) from q"
neon_local safekeeper start 2 >/dev/null
