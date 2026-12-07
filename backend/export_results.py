"""Export the latest Analyst model-selection results to CSV.

Usage (from the backend folder):
    python export_results.py

Writes dataset/model_selection.csv with one row per SKU: selected model,
validation MAPE, naive baseline MAPE, improvement, RMSE/MAE/R2 and the
plain-language reason the model was chosen.
"""
import csv
import os

import db

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "dataset")
FIELDS = ["sku", "name", "category", "selected_model", "validation_mape", "naive_mape",
          "improvement_points", "rmse", "mae", "r2", "reason"]


def export():
    run = db.latest_run()
    if run is None:
        raise SystemExit("No saved run found. Run `python train.py` first.")
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "model_selection.csv")
    skus = run["analyst"]["skus"]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for sku in skus:
            comp = next(row for row in sku["comparison"] if row["selected"])
            writer.writerow(dict(
                sku=sku["id"], name=sku["name"], category=sku["category"],
                selected_model=sku["selected_model"], validation_mape=sku["selection_score"],
                naive_mape=sku["baseline_score"], improvement_points=sku["improvement"],
                rmse=comp["rmse"], mae=comp["mae"], r2=comp["r2"], reason=sku["reason"],
            ))
    print(f"Wrote {path} for {len(skus)} SKUs")
    return path


if __name__ == "__main__":
    export()
