"""Durable, lease-based batch inference with multiple worker processes."""
import argparse
import math
import sqlite3
import time
import uuid
from concurrent.futures import ProcessPoolExecutor


def connect(path):
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY, value REAL NOT NULL, result REAL,
        lease REAL DEFAULT 0, owner TEXT, attempts INTEGER DEFAULT 0)""")
    return db


def submit(db, key, value):
    if not key or not math.isfinite(value):
        raise ValueError("Use a stable key and finite input")
    db.execute("INSERT OR IGNORE INTO jobs(id,value) VALUES (?,?)", (key,value))
    if db.execute("SELECT value FROM jobs WHERE id=?", (key,)).fetchone()[0] != value:
        raise ValueError("Key already assigned to a different input")


def claim(db, now):
    token = uuid.uuid4().hex
    row = db.execute("""UPDATE jobs SET owner=?, lease=?, attempts=attempts+1
        WHERE id=(SELECT id FROM jobs WHERE result IS NULL AND lease<=?
        AND attempts<3 ORDER BY rowid LIMIT 1) RETURNING id,value""",
                     (token, now+30, now)).fetchone()
    return (*row, token) if row else None


def finish(db, key, token, result):
    return db.execute("""UPDATE jobs SET result=?, owner=NULL, lease=0
        WHERE id=? AND owner=? AND result IS NULL""", (result,key,token)).rowcount


def worker(path):
    db = connect(path)
    count = 0
    try:
        while task := claim(db, time.time()):
            key, x, token = task
            score = 1/(1+math.exp(-max(-50,min(50,1.5*x-.3))))
            count += finish(db, key, token, score)
        return count
    finally:
        db.close()


def run(path, workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return sum(pool.map(worker, [path]*workers))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, choices=range(1,9), default=2)
    p.add_argument("--db", default="queue.db")
    args = p.parse_args()
    db = connect(args.db)
    db.execute("PRAGMA journal_mode=WAL")
    for i in range(100):
        submit(db, f"demo-{i}", (i-50)/10)
    print("New results", run(args.db, args.workers))
    print("Total, completed", db.execute("SELECT count(*),count(result) FROM jobs").fetchone())
    db.close()
