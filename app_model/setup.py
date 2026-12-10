"""
setup.py - make sure the database is ready: the tables exist and the data is loaded.

Why it is needed: DATA/app.db is in .gitignore, so a fresh clone (or a freshly deployed
app) starts with NO database. Without this, the Dashboard and Manage pages fail with
"no such table: records". It is safe to call on every page load: it only does work
when something is missing.
"""

from pathlib import Path

from app_model.records import TABLE, load_csv
from app_model.schema import create_user_table

CSV_FILE = Path(__file__).parent.parent / "DATA" / "raw.csv"


def table_exists(conn, name):
    """True if a table with this name is in the database."""
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (name,))
    return cur.fetchone() is not None


def ensure_ready(conn, csv_path=CSV_FILE):
    """Create the users table, and load raw.csv if the records table is missing.

    Returns a short word saying what happened: 'ready', 'loaded' or 'no data'.
    """
    create_user_table(conn)
    if table_exists(conn, TABLE):
        return "ready"
    if not Path(csv_path).exists():
        return "no data"          # raw.csv is missing: run fetch_data.py first
    load_csv(conn, csv_path)
    return "loaded"
