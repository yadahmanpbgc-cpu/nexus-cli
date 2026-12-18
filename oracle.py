
#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime
import re

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "sentinel.log"
REPORTS = ROOT / "reports"

if not LOG.is_file():
    raise SystemExit("ERROR: sentinel.log not found.")

REPORTS.mkdir(exist_ok=True)

findings = []
cycles = 0
stamp = "Unknown time"

for line in LOG.read_text().splitlines():

    line = line.strip()

    match = re.match(r"^\[(\d{4}-.*?)\]", line)
    if match:
        stamp = match.group(1)
        line = line[match.end():].strip()

    if "Monitoring cycle completed." in line:
        cycles += 1

    if line.startswith("CHANGED "):
        findings.append((
            stamp, "MEDIUM", line,
            "Review file content and permissions."
        ))

    elif line.startswith(("ADDED ", "REMOVED ")):
        findings.append((
            stamp, "MEDIUM", line,
            "Verify whether the file change was authorized."
        ))

    elif line.startswith("+ tcp"):
        findings.append((
            stamp, "LOW", line,
            "Identify the listening service."
        ))

    elif line.startswith("- tcp"):
        findings.append((
            stamp, "INFO", line,
            "Verify expected service shutdown."
        ))

    elif line.startswith("[ERROR]"):
        findings.append((
            stamp, "MEDIUM", line,
            "Investigate monitoring failure."
        ))

now = datetime.now().astimezone()

report = [
    "PROJECT NEXUS V4.0 ORACLE",
    "SECURITY ANALYSIS REPORT",
    "=" * 45,
    f"Generated: {now.isoformat()}",
    f"Completed cycles: {cycles}",
    f"Recorded observations: {len(findings)}",
    ""
]

for level in ("MEDIUM", "LOW", "INFO"):
    count = sum(f[1] == level for f in findings)
    report.append(f"{level}: {count}")

report.append("\nSECURITY FINDINGS\n")

for stamp, level, evidence, action in findings:
    report.extend([
        f"[{level}] {stamp}",
        f"Evidence: {evidence}",
        f"Action: {action}",
        ""
    ])

report.append(
    "Changes are not proof of compromise."
)

report.append(
    "Repeated observations may describe one event."
)

output = "\n".join(report)

filename = REPORTS / (
    now.strftime("oracle-%Y%m%d-%H%M%S") + ".txt"
)

filename.write_text(output, encoding="utf-8")

print(output)
print(f"\nReport saved: {filename}")
