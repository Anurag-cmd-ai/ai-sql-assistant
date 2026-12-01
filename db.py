"""
db.py - everything about MySQL:
connect, read table structure, run queries, and check the SQL is safe.
"""

import os
import re
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine, inspect, text

# The AI is never allowed to use these words
FORBIDDEN_WORDS = [
    "insert", "update", "delete", "drop", "alter",
    "truncate", "create", "grant", "revoke", "rename",
]


def get_settings():
    """Read the database settings from the environment (.env file)."""
    return {
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "3306"),
        "name": os.getenv("DB_NAME", "mystore"),
    }


def get_engine():
    """Create the connection engine (it connects only when first used)."""
    s = get_settings()
    # quote_plus makes passwords with symbols like @ or # safe to use
    password = quote_plus(s["password"])
    url = f"mysql+pymysql://{s['user']}:{password}@{s['host']}:{s['port']}/{s['name']}"
    return create_engine(url)


def test_connection(engine):
    """Try a tiny query. Returns (True/False, message)."""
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
            row_count = conn.execute(text(f"SELECT COUNT(*) FROM `{name}`")).scalar()
            overview.append({"table": name, "columns": columns, "rows": row_count})
    return overview


def get_schema(engine):
    """Return the CREATE TABLE statement of every table (the AI reads this)."""
    parts = []
    with engine.connect() as conn:
        for name in inspect(engine).get_table_names():
            row = conn.execute(text(f"SHOW CREATE TABLE `{name}`")).fetchone()
            parts.append(row[1])
    return "\n\n".join(parts)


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
