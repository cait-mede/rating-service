import sqlite3
from contextlib import contextmanager

DB = "ratings.db"

def conn():
    return sqlite3.connect(DB)

@contextmanager
def get_db():
    c = conn()
    try:
        yield c
    finally:
        c.close()

def init():
    with get_db() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            app_id TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            comment TEXT,
            PRIMARY KEY (app_id, entity_id, user_id)
        )
        """)
        db.commit()
