"""The dashboard. Same file in 2 places:
- in Codespaces:     streamlit run site/app.py   (normal Streamlit, on a server)
- on GitHub Pages:   index.html runs it in the browser with stlite (Streamlit in WebAssembly, no server)
It only reads the CSV files written by the pipeline (step 4, export)."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"

st.set_page_config(page_title="Hermez Energies · fuel control tower", page_icon="⛽", layout="wide")

daily = pd.read_csv(DATA / "daily_tank.csv", parse_dates=["date"])
alerts = pd.read_csv(DATA / "alerts.csv", parse_dates=["date"])
forecast = pd.read_csv(DATA / "forecast.csv")
crisis = pd.read_csv(DATA / "crisis_daily.csv", parse_dates=["date"])
updated = json.loads((DATA / "meta.json").read_text())["updated"]
daily["tank"] = daily["station"] + " · " + daily["product"]
TANKS = sorted(daily["tank"].unique())

st.title("⛽ Hermez Energies: fuel control tower")
st.caption(f"6 stations · 2 products · {daily['date'].min():%d %b} → {daily['date'].max():%d %b %Y} · "
           f"updated {updated} · fictional company, simulated data (teaching project)")

# ---- 1. The headline numbers
per_tank = daily.groupby("tank")["variance"].sum().sort_values()
short = alerts[alerts["alert"].str.contains("Short delivery")]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Alerts", len(alerts))
c2.metric(f"Litres lost: {per_tank.index[0]}", f"{-per_tank.iloc[0]:,.0f} L")
c3.metric("Litres missing at delivery", f"{-short['liters'].sum():,.0f} L")
c4.metric("Days a tank ran dry", int((daily["sold"] == 0).sum()))

tab1, tab2, tab3, tab4 = st.tabs(["🔍 Where did the fuel go?", "⚠️ Alerts", "📈 Forecast", "🛢️ Hermez crisis"])

# ---- 2. Reconciliation: measured stock vs expected stock
with tab1:
    st.markdown("**Expected stock** = stock this morning + received − sold. "
                "**Variance** = measured stock tomorrow − expected. Near 0 is normal; always negative = a leak.")
    left, right = st.columns([2, 3])
    with left:
        st.markdown("Total variance per tank (litres, 60 days)")
        st.bar_chart(per_tank, horizontal=True, color="#E0161E", height=380)
    with right:
        tank = st.selectbox("Choose a tank", TANKS, index=TANKS.index("Fès · Gasoil"))
        one = daily[daily["tank"] == tank].assign(cumulative_variance=lambda d: d["variance"].cumsum())
        st.markdown(f"**{tank}**: cumulative variance (litres)")
        st.line_chart(one, x="date", y="cumulative_variance", color="#1D3A7A", height=330)

# ---- 3. Alerts
with tab2:
    st.dataframe(alerts, hide_index=True,
                 column_config={"date": st.column_config.DateColumn("date", format="ddd D MMM")})
    st.caption("Rules: leak = variance over 7 days ≤ −500 L · short delivery = received < note − 100 L · "
               "run-out = stock + today's delivery < 1 day of forecast sales.")

# ---- 4. Forecast: the simplest model, the average of the last 7 days
with tab3:
    left, right = st.columns([3, 2])
    with left:
        tank = st.selectbox("Tank", TANKS, index=TANKS.index("Casablanca · Gasoil"), key="fc")
        one = daily[daily["tank"] == tank]
        st.markdown(f"**{tank}**: litres sold vs forecast (7-day average)")
        st.line_chart(one, x="date", y=["sold", "forecast_sold"], color=["#1D3A7A", "#2DA44E"], height=330)
        st.caption("Look at 10 November: the average did not see the panic coming. A model is only as good "
                   "as the past it learns from.")
    with right:
        st.markdown("**Days until empty** (if nobody delivers)")
        st.dataframe(forecast[["station", "product", "stock_now", "liters_per_day", "days_until_empty"]],
                     hide_index=True, height=420)

# ---- 5. The Hermez crisis: Brent price vs litres sold
with tab4:
    st.markdown("From 10 November the strait of Hermez is blocked: Brent jumps, pump prices follow, "
                "people fill up in panic for 3 days, then buy less.")
    st.markdown("Brent (USD per barrel)")
    st.line_chart(crisis, x="date", y="brent_usd", color="#E0161E", height=200)
    st.markdown("Litres sold per day, all stations")
    st.bar_chart(crisis, x="date", y="liters_sold", color="#1D3A7A", height=200)

with st.expander("🛠️ How this page is built"):
    st.markdown(
        "4 CSV sources → `load.py` (Postgres `raw`) → SQL (`staging`, `mart`) → `check.py` (quality tests) → "
        "`export.py` (CSV) → this Streamlit page, published for free on **GitHub Pages** by one GitHub Actions "
        "workflow. Built and tested in **GitHub Codespaces**."
    )
