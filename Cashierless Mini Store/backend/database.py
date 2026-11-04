"""SQLite helpers: connection manager, schema and seed data."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "store.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(tag TEXT PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, customer TEXT, created REAL, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS basket(session TEXT, tag TEXT, qty INTEGER, PRIMARY KEY(session, tag));
CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY AUTOINCREMENT, session TEXT, customer TEXT, total REAL, ts REAL);
CREATE TABLE IF NOT EXISTS sale_items(sale INTEGER, tag TEXT, name TEXT, qty INTEGER, price REAL);
CREATE TABLE IF NOT EXISTS admins(username TEXT PRIMARY KEY, pw_hash TEXT);
"""

@contextmanager
def get_db():
    """Yields a connection; commits on success, rolls back on error, always closes."""
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    with get_db() as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT OR IGNORE INTO products VALUES(?,?,?,?)", [
            ("P001", "Cola", 120, 20), ("P002", "Chips", 80, 30),
            ("P003", "Biscuits", 60, 25), ("P004", "Juice", 100, 15)])
        db.execute("INSERT OR IGNORE INTO admins VALUES(?,?)",
                   ("admin", generate_password_hash("admin123")))
