"""Database connection helper: SQLite by default, MySQL or MariaDB when MYSQL_URL is set.

    export MYSQL_URL="mysql://user:password@localhost:3306/reviews"
"""

import os
import sqlite3
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402


def connect():
    """Return (connection, placeholder) for the chosen database."""
    url = os.environ.get("MYSQL_URL")
    if not url:
        config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(config.SQLITE_PATH), "?"

    import pymysql  # only needed for MySQL

    parts = urlparse(url)
    connection = pymysql.connect(
        host=parts.hostname or "localhost",
        port=parts.port or 3306,
        user=unquote(parts.username or ""),
        password=unquote(parts.password or ""),
        database=parts.path.lstrip("/"),
        charset="utf8mb4",
    )
    return connection, "%s"


def run_script(connection, sql_text: str):
    """Run a script of ;-separated statements (comments allowed)."""
    cursor = connection.cursor()
    for statement in split_statements(sql_text):
        cursor.execute(statement)
    connection.commit()


def split_statements(sql_text: str) -> list:
    lines = [line for line in sql_text.splitlines() if not line.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def query(connection, sql: str):
    """Run one SELECT and return (column names, rows)."""
    cursor = connection.cursor()
    cursor.execute(sql)
    columns = [d[0] for d in cursor.description]
    return columns, cursor.fetchall()
