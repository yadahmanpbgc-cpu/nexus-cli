
#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime
import re

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "sentinel.log"
REPORTS = ROOT / "reports"

if not LOG.is_file():
    raise SystemExit("ERROR: Missing sentinel.log")

REPORTS.mkdir(exist_ok=True)

episodes = []
active = {}
stamp = None

for raw in LOG.read_text().splitlines():

    line = raw.strip()
    match = re.match(r"^\[(\d{4}-.*?)\]", line)

    if match:
        stamp = datetime.fromisoformat(match.group(1))
        line = line[match.end():].strip()

    if stamp is None:
        continue

    if line.startswith("0 changed paths"):
        active.clear()
        continue

    if not line.startswith(
        ("CHANGED ", "ADDED ", "REMOVED ")
    ):
        continue

    event = active.get(line)

    if event:
        gap = (stamp - event["last"]).total_seconds()
    else:
        gap = 999

    if event and 0 <= gap <= 90:
        event["count"] += 1
        event["last"] = stamp
    else:
        event = {
            "evidence": line,
            "first": stamp,
            "last": stamp,
            "count": 1
        }

        episodes.append(event)
        active[line] = event

report = [
    "NEXUS V5.0 CORTEX",
    "BEHAVIORAL SECURITY REPORT",
    "=" * 40,
    f"Observations: {sum(e['count'] for e in episodes)}",
    f"Correlated episodes: {len(episodes)}",
    ""
]

for event in episodes:

    duration = int(
        (event["last"] - event["first"]).total_seconds()
    )

    score = min(
        100,
        30 + event["count"] * 5
        + min(duration // 30, 30)
    )

    if score >= 75:
        level = "HIGH"
    elif score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    report.extend([
        f"[{level}] {event['evidence']}",
        f"Anomaly score: {score}/100",
        f"Observations: {event['count']}",
        f"Observed span: {duration} seconds",
        f"First seen: {event['first']}",
        f"Last seen: {event['last']}",
        "Action: Verify authorized changes.",
        "-" * 40
    ])

report.append(
    "Scores are heuristic, not proof of compromise."
)

output = "\n".join(report)

name = datetime.now().strftime(
    "cortex-%Y%m%d-%H%M%S-%f.txt"
)

destination = REPORTS / name
destination.write_text(output, encoding="utf-8")

print(output)
print(f"\nReport saved: {destination}")
