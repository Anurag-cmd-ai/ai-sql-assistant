import os
import re
import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.pool import NullPool

# The AI is never allowed to use these words
FORBIDDEN_WORDS = [
    "insert", "update", "delete", "drop", "alter",
    "truncate", "create", "grant", "revoke", "rename",
    "pragma", "attach", "detach", "replace",
]


def get_db_path():
    """Path of the SQLite file. Set DB_FILE in .env / secrets to use another one."""
    file_name = os.getenv("DB_FILE", "mystore.db")
    return (Path(__file__).resolve().parent / file_name).resolve()


def get_settings():
    """Small dictionary used by the sidebar."""
    return {"file": get_db_path().name}


def get_engine():
    """Create the connection engine.

    The file is opened with mode=ro (read-only), so SQLite itself refuses
    every write, even if a bad query gets past is_safe_sql().
    """
    path = get_db_path()

    def connect():
        return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)

    return create_engine("sqlite://", creator=connect, poolclass=NullPool)


def test_connection(engine):
    """Try a tiny query. Returns (True/False, message)."""
    if not get_db_path().exists():
        return False, f"Database file not found: {get_db_path().name}"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connected"
    except Exception as error:
        return False, f"Connection failed: {error}"


def get_table_overview(engine):
    """For each table return its name, column names and number of rows."""
    inspector = inspect(engine)
    overview = []
    with engine.connect() as conn:
        for name in inspector.get_table_names():
            columns = [col["name"] for col in inspector.get_columns(name)]
            row_count = conn.execute(text(f'SELECT COUNT(*) FROM "{name}"')).scalar()
            overview.append({"table": name, "columns": columns, "rows": row_count})
    return overview


def get_schema(engine):
    """Return the CREATE TABLE statement of every table (the AI reads this)."""
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT sql FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL"
        )).fetchall()
    return "\n\n".join(row[0] for row in rows)


def run_query(engine, sql):
    """Run a SELECT query and return the result as a pandas table (DataFrame)."""
    return pd.read_sql(text(sql), engine)


def is_safe_sql(sql):
    """Check the query is a harmless SELECT. Returns (True/False, message)."""
    lower_sql = sql.lower()

    if not lower_sql.startswith("select"):
        return False, "Only SELECT queries are allowed."

    if ";" in lower_sql:
        return False, "Only one SQL statement is allowed."

    for word in FORBIDDEN_WORDS:
        # \b makes sure we match whole words only
        if re.search(r"\b" + word + r"\b", lower_sql):
            return False, f"The word '{word}' is not allowed."

    return True, "OK"


def add_limit(sql, max_rows):
    """Add LIMIT to the query if the AI did not add one."""
    if re.search(r"\blimit\b", sql.lower()):
        return sql
    return f"{sql}\nLIMIT {max_rows}"
