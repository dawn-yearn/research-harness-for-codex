"""Recompute the development score from the recorded measurement pairs."""
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
model_path = root / "model.json"
model = json.loads(model_path.read_text(encoding="utf-8"))
with (root / "dev.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
errors = [abs(float(row["measured"]) - model["offset"] - float(row["reference"])) for row in rows]
mae = sum(errors) / len(errors)
passed = len(rows) == 3 and mae <= 0.4
print(json.dumps({"scope": "DEV", "n": len(rows), "mae": mae, "pass": passed,
                  "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest()}))
raise SystemExit(0 if passed else 1)
