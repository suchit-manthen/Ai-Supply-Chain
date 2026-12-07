import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "backend" / "data" / "stocksense.db"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
row = conn.execute(
    "SELECT run_id, dataset_json, config_json, owner_json, analyst_json "
    "FROM runs WHERE status='completed' AND config_json LIKE '%\"source\": \"synthetic\"%' "
    "ORDER BY created_at DESC LIMIT 1"
).fetchone()

run_id = row["run_id"]
dataset = json.loads(row["dataset_json"])
config = json.loads(row["config_json"])
owner = json.loads(row["owner_json"])
analyst = json.loads(row["analyst_json"])

print("RUN", run_id)
print("DATASET", json.dumps(dataset, indent=1)[:1200])
print("CONFIG", json.dumps(config, indent=1)[:1200])
print("OWNER KEYS", list(owner.keys()))
print("ANALYST KEYS", list(analyst.keys()))
print("ANALYST SKU[0] KEYS", list(analyst["skus"][0].keys()))
print("COMPARISON[0]", json.dumps(analyst["skus"][0]["comparison"], indent=1)[:1600])
print("OWNER SAMPLE", json.dumps(owner, indent=1)[:1500])

out = Path(__file__).resolve().parent / "_run_dump.json"
out.write_text(json.dumps(dict(run_id=run_id, dataset=dataset, config=config, owner=owner, analyst=analyst), indent=1), encoding="utf-8")
print("WROTE", out)
