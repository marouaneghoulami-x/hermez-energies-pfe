"""Generates the 4 CSV files of lab/data/incoming/ (deterministic: same files every time).

Not part of the pipeline: it plays the role of the 4 source systems of Hermez Energies.
The story: 60 days of sales in 6 stations, a slow leak in Fès, a short delivery to Tanger, and the
"Hermez crisis" (oil price shock, panic buying, then demand drops) from 10 November 2026.
Run: python tools/make_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "lab" / "data" / "incoming"
START, DAYS, CRISIS = date(2026, 10, 1), 60, 40          # crisis = day 40 = 10 Nov 2026
STATIONS = {  # base litres sold per day: gasoil, essence
    "Casablanca": (9000, 4000), "Rabat": (7000, 3500), "Tanger": (6000, 3000),
    "Fès": (5500, 2500), "Marrakech": (6500, 3200), "Agadir": (5000, 2400),
}
PRODUCTS = {"Gasoil": (40000, 12.40, 2.20), "Essence": (25000, 14.10, 2.40)}  # capacity, price, crisis increase
LEAK = ("Fès", "Gasoil", 25, 160)            # station, product, from day, litres lost per night
SHORT = ("Tanger", "Essence", 33, 1450)      # station, product, day, litres missing at delivery
NO_TRUCKS = ("Casablanca", range(40, 43))    # depot saturated during the panic


def day_factor(d):
    weekday = (START + timedelta(d)).weekday()
    f = {4: 1.10, 5: 1.10, 6: 0.85}.get(weekday, 1.0)
    if CRISIS <= d < CRISIS + 3:
        f *= 1.6                              # panic buying
    elif d >= CRISIS + 3:
        f *= 0.88                             # prices up, people drive less
    return f


sales, readings, deliveries = [], [], []
for station, bases in STATIONS.items():
    for (product, (capacity, price, increase)), base in zip(PRODUCTS.items(), bases, strict=True):
        stock = capacity * 0.6
        pending = 0  # delivery ordered yesterday, arrives today
        for d in range(DAYS):
            day = (START + timedelta(d)).isoformat()
            readings.append([day, station, product, round(stock)])
            received = 0
            if pending:
                note = pending
                received = note + random.randint(-30, 30)
                if (station, product, d) == SHORT[:3]:
                    received = note - SHORT[3]
                deliveries.append([day, station, product, note, received, f"TRK-{random.randint(100, 140)}"])
                pending = 0
            sold = min(stock + received, base * day_factor(d) * random.gauss(1, 0.06))
            p = price + (increase if d >= CRISIS else 0)
            sales.append([day, station, product, round(sold), f"{p:.2f}"])
            loss = LEAK[3] + random.randint(-25, 25) if (station, product) == LEAK[:2] and d >= LEAK[2] else 0
            noise = random.gauss(0, 0.002 * sold)  # gauge accuracy, temperature
            stock = max(0, stock + received - sold - loss + noise)
            blocked = station == NO_TRUCKS[0] and d + 1 in NO_TRUCKS[1]
            if stock < 0.35 * capacity and not blocked:
                pending = int(round(capacity * 0.6, -3))

# a few real-life data problems, for the cleaning step
sales.append(list(sales[2 * 60 + 12]))                 # Rabat gasoil, day 12, exported twice
for row in sales[5 * 2 * 60 + 5: 5 * 2 * 60 + 8]:      # Agadir rows typed in capitals
    row[1] = row[1].upper()
for row in readings[3 * 2 * 60 + 50: 3 * 2 * 60 + 53]: # Fès written without the accent
    row[1] = "Fes"

oil = []
for d in range(DAYS):
    brent = random.gauss(74, 1.2) if d < CRISIS - 2 else random.gauss(84, 2) if d < CRISIS else random.gauss(112, 4)
    oil.append([(START + timedelta(d)).isoformat(), f"{brent:.2f}"])

OUT.mkdir(parents=True, exist_ok=True)
files = {
    "sales.csv": (["date", "station", "product", "liters_sold", "price_mad"], sales),
    "tank_readings.csv": (["date", "station", "product", "stock_liters"], readings),
    "deliveries.csv": (["date", "station", "product", "delivery_note_liters", "received_liters", "truck"],
                       deliveries),
    "oil_prices.csv": (["date", "brent_usd"], oil),
}
for name, (header, rows) in files.items():
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")
