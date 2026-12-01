"""Local SQLite research anchor. Whole-database rollback is NOT prevented."""
import sqlite3, json
from continuity import accept

def initialize(path, genesis):
    # Explicit initialization only; never silently recreate missing state.
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE anchor (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)")
        db.execute("INSERT INTO anchor VALUES (1, ?)", (json.dumps(genesis),))

def connect(path):
    from pathlib import Path
    return sqlite3.connect(Path(path).resolve().as_uri()+"?mode=rw", uri=True, isolation_level=None)

def read(path):
    db = connect(path)
    try:
        row = db.execute("SELECT payload FROM anchor WHERE id=1").fetchone()
        if row is None:
            raise ValueError("missing anchor")
        return json.loads(row[0])
    finally:
        db.close()

def advance(path, envelope, key):
    db = connect(path)
    try:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT payload FROM anchor WHERE id=1").fetchone()
        if row is None:
            raise ValueError("missing anchor")
        next_anchor = accept(envelope, json.loads(row[0]), key)
        db.execute("UPDATE anchor SET payload=? WHERE id=1", (json.dumps(next_anchor),))
        db.execute("COMMIT")
        return next_anchor
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    finally:
        db.close()
