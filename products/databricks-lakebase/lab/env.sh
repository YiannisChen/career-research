# source 后使用。LAB 默认 /tmp/lakebase-lab
export LAB=${LAB:-/tmp/lakebase-lab}
export PATH=$LAB/neon/target/release:$LAB/neon/pg_install/v17/bin:$PATH
export LD_LIBRARY_PATH=$LAB/neon/pg_install/v17/lib
export NEON_REPO_DIR=$LAB/run/.neon
export POSTGRES_DISTRIB_DIR=$LAB/neon/pg_install
export PGHOST=127.0.0.1 PGPORT=5462 PGUSER=cloud_admin PGDATABASE=postgres
