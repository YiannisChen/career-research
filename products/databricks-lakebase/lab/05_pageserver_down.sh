# pageserver 停掉后：compute 还能做什么
. "$(dirname "$0")/env.sh"; cd "$LAB/run"
psql -qc "drop table if exists w" -c "create table w(id int)" -c "insert into w values (0)"
run() { t0=$(date +%s%N); out=$(timeout $1 psql -Atq -d "$2" -c "$3" 2>&1); rc=$?; t1=$(date +%s%N); echo "$4: 退出码 $rc，$(( (t1-t0)/1000000 )) ms $out"; }
scan="select sum(abalance) from pgbench_accounts"
run 120 s100 "$scan" "健康时扫描大表"
neon_local pageserver stop --id 1 >/dev/null; echo "--- 停掉 pageserver"
run 10 postgres "insert into w values (1)" "写小表"
run 10 s100 "$scan" "扫描大表"
psql -Atc "select state || ' | ' || coalesce(wait_event,'-') || ' | ' || left(query,30) from pg_stat_activity where pid <> pg_backend_pid() and state='active' and backend_type='client backend'" 2>&1 & p=$!; sleep 10; kill $p 2>/dev/null && echo "连查 pg_stat_activity 也 10 s 没有返回"
neon_local pageserver start --id 1 >/dev/null; echo "--- 恢复 pageserver"
sleep 5
run 60 postgres "select string_agg(id::text, ',' order by id) from w" "w 表内容"
run 120 s100 "$scan" "扫描大表"
