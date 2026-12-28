"""Step 1 · LOAD: copy the 4 CSV files, as they are, into Postgres (schema raw)."""
import psycopg

from pipeline.config import DATABASE_URL, INCOMING_DIR, SOURCES, SQL_DIR


def run():
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute((SQL_DIR / "01_raw.sql").read_text(encoding="utf-8"))
        for file, table in SOURCES.items():
            conn.execute(f"TRUNCATE raw.{table}")  # full reload: running twice never duplicates
            with conn.cursor().copy(f"COPY raw.{table} FROM STDIN WITH CSV HEADER") as copy:
                copy.write((INCOMING_DIR / file).read_bytes())
            rows = conn.execute(f"SELECT count(*) FROM raw.{table}").fetchone()[0]
            print(f"  {file:<18} -> raw.{table}: {rows} rows")
