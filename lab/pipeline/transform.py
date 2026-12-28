"""Step 2 · TRANSFORM: run the SQL files in order (raw -> staging -> mart). The logic lives in the SQL."""
import psycopg

from pipeline.config import DATABASE_URL, SQL_DIR

SQL_FILES = ["02_staging.sql", "03_reconciliation.sql", "04_alerts.sql", "05_forecast.sql"]


def run():
    with psycopg.connect(DATABASE_URL) as conn:
        for name in SQL_FILES:
            conn.execute((SQL_DIR / name).read_text(encoding="utf-8"))
            print(f"  ran sql/{name}")
