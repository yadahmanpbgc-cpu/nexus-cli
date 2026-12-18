
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

os.umask(0o077)

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"

print("=" * 48)
print("NEXUS V13.0 FUSION")
print("LIVE SECURITY INTEGRATION ENGINE")
print("=" * 48)

before = set(REPORTS.glob("watchdog-*.json"))

result = subprocess.run(
    [sys.executable, str(BASE / "watchdog.py")],
    cwd=BASE
)

if result.returncode != 0:
    sys.exit("WATCHDOG execution failed.")

new_reports = set(
    REPORTS.glob("watchdog-*.json")
) - before

if len(new_reports) != 1:
    sys.exit("Unable to identify new report.")

latest = new_reports.pop()

with latest.open() as file:
    report = json.load(file)

incidents = []

for item in report.get("findings", []):
    severity = item.get("severity", "INFO").upper()

    if severity not in ("LOW", "MEDIUM", "HIGH"):
        continue

    incidents.append({
        "source": "WATCHDOG",
        "severity": severity,
        "finding": (
            item["source"] + ": " +
            item["description"]
        )
    })

print("-" * 48)
print("Source report:", latest.name)
print("Actionable findings:", len(incidents))

if not incidents:
    print("No new actionable findings.")
    print("FUSION COMPLETE")
    sys.exit(0)

stamp = datetime.now().strftime(
    "%Y%m%d-%H%M%S-%f"
)

output = REPORTS / (
    f"synapse-input-watchdog-{stamp}.json"
)

with output.open("x") as file:
    json.dump(incidents, file, indent=2)

print("Incident input saved:", output.name)

result = subprocess.run(
    [sys.executable, str(BASE / "synapse.py")],
    cwd=BASE
)

if result.returncode != 0:
    sys.exit("SYNAPSE import failed.")

print("FUSION COMPLETE")
print("Analyst review required.")
