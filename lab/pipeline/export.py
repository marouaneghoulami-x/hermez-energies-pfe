"""Step 4 · EXPORT: copy the mart tables to CSV files for the dashboard (GitHub Pages only serves files)."""
import json
from datetime import datetime, timezone

import psycopg

from pipeline.config import DATABASE_URL, SITE_DATA_DIR

TABLES = ["daily_tank", "alerts", "forecast", "crisis_daily"]


def run():
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    with psycopg.connect(DATABASE_URL) as conn, conn.cursor() as cur:
        for table in TABLES:
            path = SITE_DATA_DIR / f"{table}.csv"
            with cur.copy(f"COPY (SELECT * FROM mart.{table}) TO STDOUT WITH CSV HEADER") as copy, \
                    open(path, "wb") as f:
                for block in copy:
                    f.write(block)
            print(f"  exported mart.{table} -> site/data/{table}.csv")
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (SITE_DATA_DIR / "meta.json").write_text(json.dumps({"updated": updated}), encoding="utf-8")
