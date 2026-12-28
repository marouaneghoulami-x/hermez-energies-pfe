# ⛽ Hermez Energies: where did the fuel go?

**A final-year project (PFE) idea in data engineering, from the YouTube series by DataMaroc Bootcamps.**
Python · PostgreSQL · SQL · Streamlit · GitHub Codespaces · GitHub Actions · GitHub Pages · **0 DH**

> Hermez Energies is a **fictional** fuel distributor and every number here is **simulated** for teaching.
> Any resemblance to a real company is a coincidence.

📑 **Slides of the video**: [`docs/Hermez_Energies_slides.pdf`](docs/Hermez_Energies_slides.pdf) ·
📄 **1-page PFE sheet** (problem statement, report outline, jury questions): [`docs/PFE_SHEET.pdf`](docs/PFE_SHEET.pdf)

---

## The story

Hermez Energies runs 6 stations (Casablanca, Rabat, Tanger, Fès, Marrakech, Agadir) and sells 2 products
(Gasoil, Essence). Every day, 4 systems each write their own file:

| Source | What it says | File |
|---|---|---|
| Point of sale | litres sold per station, product and day, and the price | `sales.csv` |
| Tank gauges | litres in each tank every morning | `tank_readings.csv` |
| Logistics | deliveries: litres on the delivery note vs litres really received | `deliveries.csv` |
| Market | Brent price, USD per barrel | `oil_prices.csv` |

Then on **10 November 2026** the strait of Hermez is blocked. Brent jumps from about 74 to 112 USD, pump prices
follow, people fill up in panic, and one station runs dry.

Nobody at Hermez can answer 3 simple questions, because the answer is spread across 4 files:

1. **Where did the fuel go?** Is fuel disappearing between what we receive, what we sell and what is left in the tank?
2. **Did every truck deliver what it was paid for?**
3. **Which station will run dry first?**

This project answers them with one small data pipeline.

## The pipeline

```
 4 CSV files ──► load.py ──► Postgres                      ──► check.py ──► export.py ──► Streamlit dashboard
 (sources)                    raw ─► staging ─► mart          (quality)      (CSV)          on GitHub Pages
                                     clean     answers
```

| Step | File | What it does |
|---|---|---|
| 1. Load | `lab/pipeline/load.py` | copies the 4 files, as they are, into the `raw` schema |
| 2. Transform | `lab/sql/02…05_*.sql` | `staging` = cleaned data (duplicates, city spellings); `mart` = the answers |
| 3. Check | `lab/pipeline/check.py` | 6 data quality tests: one failure stops everything |
| 4. Export | `lab/pipeline/export.py` | writes the `mart` tables to CSV for the dashboard |

The idea behind the main table (`mart.daily_tank`) fits in one line:

```
expected stock tomorrow = stock this morning + litres received - litres sold
variance                = measured stock tomorrow - expected stock tomorrow
```

A variance near 0 is normal. A variance that stays negative night after night is fuel that disappears.

## Run it (nothing to install on your PC)

1. **Fork** this repo (button top right) to get your own copy on GitHub.
2. In your copy: **Code → Codespaces → Create codespace on main**. You get VS Code in the browser, with Python and
   a Postgres database already running.
3. In the terminal:

```bash
cd lab
pytest                      # the source files look right?
python run_pipeline.py      # load → transform → check → export
streamlit run site/app.py   # open the dashboard (port 8501)
```

4. Look at the tables yourself: open the **SQLTools** icon on the left, connection *hermez (Codespaces)*, and query
   `mart.daily_tank`, `mart.alerts`, `mart.forecast`. It asks for the password: run `echo $POSTGRES_PASSWORD` in
   the terminal and paste it.

> **No password in the code.** When the codespace is created, `.devcontainer/init-secrets.sh` writes a random
> password in `.devcontainer/.env`. That file is in `.gitignore`: it never goes to GitHub.

> Codespaces is free for personal accounts within a monthly quota. Stop your codespace when you are done.

## Publish it for free (GitHub Pages)

1. In your repo: **Settings → Secrets and variables → Actions → New repository secret**: add `POSTGRES_USER`
   (for example `hermez`) and `POSTGRES_PASSWORD` (letters and digits only). The workflow reads them; they never
   appear in the code or in the logs.
2. **Settings → Pages → Source: GitHub Actions**. In a fork, also open the **Actions** tab once and click
   **I understand my workflows, go ahead and enable them**.
3. Push to `main` (or **Actions → pipeline → Run workflow**).
4. The workflow starts a fresh Postgres, runs the tests and the pipeline, and publishes the dashboard at
   `https://<your-user>.github.io/<your-repo>/`. Put that link in your CV and in your report.

The dashboard on Pages is the same `app.py`, run in the browser with [stlite](https://github.com/whitphx/stlite)
(Streamlit in WebAssembly): no server, no cost.

## Make it YOUR PFE

This repo is a **starting point**, not a finished PFE. A jury will ask what *you* added. Ideas, from easy to hard:

- **Real data:** replace the simulated Brent with a real public price series, or add real pump prices.
- **Better forecast:** the 7-day average misses the panic of 10 November. Try a weekly pattern, then a real model,
  and measure the error before and after.
- **Smarter alerts:** send the alerts by email or Telegram, and add a rule for theft at night.
- **Data modelling:** rebuild the SQL layers with dbt, with tests and documentation.
- **Scheduling:** receive new files every day and load only the new rows (incremental loading).
- **Cloud:** move the database and the pipeline to a cloud platform when you are ready to pay for it.

A possible problem statement: *"How can a fuel distributor detect stock losses and anticipate run-outs by
reconciling its sales, tank and delivery data in a single automated pipeline?"*

## Go further with DataMaroc Bootcamps

This free series shows **what** to build and **why**. The self-paced programmes on
**[datamaroc-bootcamps.com](https://www.datamaroc-bootcamps.com)** go into the **how**: data modelling, dbt,
orchestration, cloud, streaming, and projects reviewed like in a real job.

---

`tools/make_data.py` generates the 4 source files (same files every time). It is not part of the pipeline: it plays
the role of Hermez's 4 systems.
