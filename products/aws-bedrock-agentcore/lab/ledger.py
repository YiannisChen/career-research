"""The "downstream system": a SQLite table standing in for a payment or IAM service.

It lives outside the agent process, so it survives when a session's compute is gone.
"""
import os
import sqlite3

DB = os.environ.get("LAB_DB", "ledger.db")


def connect():
    db = sqlite3.connect(DB, timeout=10, isolation_level=None)
    db.executescript(
        "CREATE TABLE IF NOT EXISTS grants(id INTEGER PRIMARY KEY, ref TEXT, user TEXT);"
        "CREATE TABLE IF NOT EXISTS requests(key TEXT PRIMARY KEY, status TEXT);"
        "CREATE TABLE IF NOT EXISTS turns(session TEXT, text TEXT);"
    )
    return db


def count(sql="SELECT count(*) FROM grants", args=()):
    return connect().execute(sql, args).fetchone()[0]
