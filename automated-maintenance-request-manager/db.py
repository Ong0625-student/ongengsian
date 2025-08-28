# db.py
# Simple SQLite helper functions using the standard library.
import sqlite3, os
DB_PATH = os.environ.get("DB_PATH", "maintenance.db")

def get_conn():
    return sqlite3.connect(DB_PATH)

def query(sql, params=(), fetch="all"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = None
    if fetch == "one":
        rows = cur.fetchone()
    elif fetch == "all":
        rows = cur.fetchall()
    conn.commit()
    conn.close()
    return rows

def init_schema():
    with open("schema.sql", "r", encoding="utf-8") as f:
        ddl = f.read()
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(ddl)
    conn.commit()
    conn.close()
