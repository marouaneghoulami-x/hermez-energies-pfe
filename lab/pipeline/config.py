"""All the settings of the pipeline, in one place."""
import os
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
INCOMING_DIR = LAB_DIR / "data" / "incoming"   # where the 4 source systems drop their CSV files
SQL_DIR = LAB_DIR / "sql"
SITE_DATA_DIR = LAB_DIR / "site" / "data"      # what the dashboard reads

# Never write a password in the code: read it from the environment.
# Codespaces: .devcontainer/.env (random) · GitHub Actions: the repository secrets.
DATABASE_URL = os.getenv("DATABASE_URL", "")

# file name -> table in the raw schema
SOURCES = {
    "sales.csv": "sales",                    # the stations' cash registers
    "tank_readings.csv": "tank_readings",    # the tank gauges, every morning
    "deliveries.csv": "deliveries",          # logistics: delivery notes and litres received
    "oil_prices.csv": "oil_prices",          # the market: Brent price, in USD per barrel
}
