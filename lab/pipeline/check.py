"""Step 3 · CHECK: data quality tests. Each query counts the BAD rows: 0 means OK. One failure stops the pipeline."""
import psycopg

from pipeline.config import DATABASE_URL

CHECKS = {
    "no duplicate sales":
        "SELECT count(*) - count(DISTINCT (date, station, product)) FROM staging.sales",
    "6 stations after cleaning":
        "SELECT abs(count(DISTINCT station) - 6) FROM staging.tank_readings",
    "every tank has 60 readings":
        "SELECT count(*) FROM (SELECT station, product FROM staging.tank_readings "
        "GROUP BY 1, 2 HAVING count(*) <> 60) t",
    "no negative stock or sales":
        "SELECT count(*) FROM mart.daily_tank WHERE stock_morning < 0 OR sold < 0",
    "a delivery never brings more than its note (+1%)":
        "SELECT count(*) FROM staging.deliveries WHERE received_liters > delivery_note_liters * 1.01",
    "the reconciliation covers the 12 tanks":
        "SELECT abs(count(DISTINCT (station, product)) - 12) FROM mart.daily_tank",
}


def run():
    failed = []
    with psycopg.connect(DATABASE_URL) as conn:
        for name, sql in CHECKS.items():
            bad = conn.execute(sql).fetchone()[0]
            print(f"  {'OK  ' if bad == 0 else 'FAIL'} {name}" + ("" if bad == 0 else f" ({bad} bad)"))
            if bad != 0:
                failed.append(name)
    if failed:
        raise SystemExit(f"Data quality checks failed: {failed}")
