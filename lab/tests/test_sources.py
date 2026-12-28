"""Data contract tests: do the 4 source files look like what the pipeline expects?
They run in 1 second, without Postgres. Run them with: pytest"""
import csv
from datetime import date

import pytest

from pipeline.config import INCOMING_DIR, SOURCES

COLUMNS = {
    "sales.csv": ["date", "station", "product", "liters_sold", "price_mad"],
    "tank_readings.csv": ["date", "station", "product", "stock_liters"],
    "deliveries.csv": ["date", "station", "product", "delivery_note_liters", "received_liters", "truck"],
    "oil_prices.csv": ["date", "brent_usd"],
}


def read(name):
    with open(INCOMING_DIR / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_every_source_has_a_file():
    assert set(SOURCES) == set(COLUMNS)
    for name in SOURCES:
        assert (INCOMING_DIR / name).exists(), f"missing {name}"


@pytest.mark.parametrize("name", COLUMNS)
def test_columns_are_the_expected_ones(name):
    with open(INCOMING_DIR / name, encoding="utf-8") as f:
        assert next(csv.reader(f)) == COLUMNS[name]


@pytest.mark.parametrize("name", COLUMNS)
def test_dates_are_real_dates(name):
    for row in read(name):
        date.fromisoformat(row["date"])          # crashes on "31/11/2026" or ""


def test_products_are_gasoil_or_essence():
    for name in ["sales.csv", "tank_readings.csv", "deliveries.csv"]:
        assert {row["product"] for row in read(name)} <= {"Gasoil", "Essence"}


def test_litres_are_never_negative():
    for row in read("sales.csv"):
        assert float(row["liters_sold"]) >= 0
    for row in read("tank_readings.csv"):
        assert float(row["stock_liters"]) >= 0
