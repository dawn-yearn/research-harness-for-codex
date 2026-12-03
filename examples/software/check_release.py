"""Read-only acceptance. The example deliberately contains a release regression."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from counter import count_interval

root = Path(__file__).resolve().parent
checks = []
for name, start, stop, expected in [("ordinary", 2, 5, 3), ("empty", 4, 4, 0)]:
    actual = count_interval(start, stop)
    checks.append({"check": name, "expected": expected, "actual": actual, "pass": actual == expected})
guide = root / "dist" / "usage.txt"
checks.append({"check": "dist/usage.txt", "pass": guide.is_file() and bool(guide.read_text(encoding="utf-8").strip())})
print(json.dumps(checks))
raise SystemExit(0 if all(row["pass"] for row in checks) else 1)
