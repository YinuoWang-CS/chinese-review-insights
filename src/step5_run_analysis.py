"""Step 5: run every query in sql/analysis.sql and save each result to outputs/<name>.csv."""

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
from src.db import connect, query, split_statements  # noqa: E402

NAME_LINE = re.compile(r"^--\s*name:\s*(\w+)\s*$", re.MULTILINE)


def load_queries() -> dict:
    """Split analysis.sql into {name: sql} using the '-- name:' lines."""
    text = (config.SQL_DIR / "analysis.sql").read_text(encoding="utf-8")
    parts = NAME_LINE.split(text)
    # parts = [header, name1, body1, name2, body2, ...]
    return {name: split_statements(body)[0] for name, body in zip(parts[1::2], parts[2::2])}


def main():
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    connection, _ = connect()
    for name, sql in load_queries().items():
        columns, rows = query(connection, sql)
        frame = pd.DataFrame(rows, columns=columns)
        frame.to_csv(config.OUTPUT_DIR / f"{name}.csv", index=False)
        print(f"\n== {name} ({len(frame)} rows)")
        print(frame.head(12).to_string(index=False))
    connection.close()


if __name__ == "__main__":
    main()
