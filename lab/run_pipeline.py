"""Run the whole pipeline, step by step: python run_pipeline.py"""
from pipeline import check, export, load, transform
from pipeline.config import DATABASE_URL

if not DATABASE_URL:
    raise SystemExit("DATABASE_URL is not set. Codespaces: rebuild the codespace. GitHub Actions: add the secrets.")

print("1/4 load")
load.run()

print("2/4 transform")
transform.run()

print("3/4 check")
check.run()

print("4/4 export")
export.run()

print("done ✔")
