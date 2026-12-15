"""Step 4: create the tables (sql/schema.sql) and load the cleaned data.

Default: SQLite file data/processed/reviews.db. Set MYSQL_URL to load into MySQL instead.
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
from src.db import connect, run_script  # noqa: E402

BATCH = 5000


def insert(connection, placeholder, table, columns, rows):
    sql = (f"INSERT INTO {table} ({', '.join(columns)}) "
           f"VALUES ({', '.join([placeholder] * len(columns))})")
    cursor = connection.cursor()
    for start in range(0, len(rows), BATCH):
        cursor.executemany(sql, rows[start:start + BATCH])
    connection.commit()
    print(f"  {table}: {len(rows):,} rows")


def as_rows(frame: pd.DataFrame) -> list:
    """DataFrame to a list of tuples with plain Python types (ints, strings)."""
    return [tuple(v.item() if hasattr(v, "item") else v for v in row)
            for row in frame.itertuples(index=False, name=None)]


def main():
    connection, placeholder = connect()
    run_script(connection, (config.SQL_DIR / "schema.sql").read_text(encoding="utf-8"))

    categories = [(cid, zh, en, group) for zh, (cid, en, group) in config.CATEGORIES.items()]
    insert(connection, placeholder, "categories",
           ["category_id", "name_zh", "name_en", "category_group"], categories)

    themes = [(tid, en, zh) for tid, (en, zh, _) in config.THEMES.items()]
    insert(connection, placeholder, "themes", ["theme_id", "theme_en", "theme_zh"], themes)

    reviews = pd.read_csv(config.CLEAN_CSV)
    insert(connection, placeholder, "reviews", list(reviews.columns), as_rows(reviews))

    for table in ["review_themes", "review_tokens"]:
        frame = pd.read_csv(config.PROCESSED_DIR / f"{table}.csv")
        insert(connection, placeholder, table, list(frame.columns), as_rows(frame))

    connection.close()


if __name__ == "__main__":
    main()
