import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "backend" / "data" / "stocksense.db"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
runs = conn.execute(
    "SELECT run_id, created_at, duration_s, status, config_json FROM runs ORDER BY created_at DESC"
).fetchall()
for r in runs:
    cfg = json.loads(r["config_json"]) if r["config_json"] else {}
    rows = conn.execute(
        "SELECT sku_id, selected_model FROM sku_results WHERE run_id=? ORDER BY sku_id",
        (r["run_id"],),
    ).fetchall()
    win = {}
    for x in rows:
        win[x["selected_model"]] = win.get(x["selected_model"], 0) + 1
    print(r["run_id"], "|", r["created_at"], "| src:", cfg.get("source"),
          "| n_skus:", cfg.get("n_skus"), "| folds:", cfg.get("n_folds"),
          "| dur:", r["duration_s"], "|", r["status"])
    print("    winners:", win)
    print("    skus:", [x["sku_id"] for x in rows])
