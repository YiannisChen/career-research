"""Shared connection helpers for the local PostgreSQL 16 lab."""
import os
import random
import time

import psycopg2
from psycopg2 import errors, extensions

DSN = os.environ.get("LAB_DSN", "host=/tmp/dsql-lab port=5461 user=postgres dbname=postgres")
RR = extensions.ISOLATION_LEVEL_REPEATABLE_READ  # the only level Aurora DSQL offers
SERIALIZABLE = extensions.ISOLATION_LEVEL_SERIALIZABLE


def connect(level=RR):
    conn = psycopg2.connect(DSN)
    conn.set_session(isolation_level=level)
    return conn


def setup(sql):
    conn = psycopg2.connect(DSN)
    with conn, conn.cursor() as cur:
        cur.execute(sql)
    conn.close()


def query(sql):
    conn = psycopg2.connect(DSN)
    with conn, conn.cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()
    conn.close()
    return rows


def run_tx(conn, work, attempts=50, backoff=True):
    """Run work(cur) in one transaction and replay the whole thing on SQLSTATE 40001.

    Returns the number of retries. Any other error is raised to the caller.
    """
    for attempt in range(attempts):
        try:
            with conn.cursor() as cur:
                work(cur)
            conn.commit()
            return attempt
        except errors.SerializationFailure:
            conn.rollback()
            if backoff:  # exponential backoff with full jitter, capped at 50 ms
                time.sleep(random.uniform(0, min(0.05, 0.001 * 2**attempt)))
        except Exception:
            conn.rollback()
            raise
    raise RuntimeError(f"gave up after {attempts} attempts")
