
import subprocess
import json
import re
import os
from pathlib import Path
from datetime import datetime

os.umask(0o077)

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

def collect(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            "ok": result.returncode == 0,
            "output": result.stdout,
            "error": result.stderr
        }
    except (OSError, subprocess.TimeoutExpired) as error:
        return {
            "ok": False,
            "output": "",
            "error": str(error)
        }

print("=" * 48)
print("NEXUS V12.0 WATCHDOG")
print("LIVE SYSTEM SECURITY ENGINE")
print("=" * 48)

sources = {
    "authentication": [
        "journalctl", "--since", "1 hour ago",
        "-t", "sudo", "-t", "sshd",
        "-t", "login", "-t", "lightdm",
        "--no-pager", "-q"
    ],
    "warnings": [
        "journalctl", "-p", "warning",
        "--since", "1 hour ago",
        "--no-pager", "-q"
    ],
    "listeners": ["ss", "-tuln"],
    "failed_services": [
        "systemctl", "--failed",
        "--no-pager", "--no-legend",
        "--plain"
    ]
}

data = {}
findings = []

for name, command in sources.items():
    data[name] = collect(command)
    status = "COLLECTED" if data[name]["ok"] else "ERROR"
    print(f"[{status}] {name}")

    if not data[name]["ok"]:
        findings.append({
            "severity": "INFO",
            "source": name,
            "description": "Collection failed"
        })

pattern = re.compile(
    r"authentication failure|failed password|"
    r"incorrect password attempt|invalid user",
    re.IGNORECASE
)

failures = [
    line for line in
    data["authentication"]["output"].splitlines()
    if pattern.search(line)
]

if failures:
    findings.append({
        "severity": "MEDIUM" if len(failures) >= 5 else "LOW",
        "source": "authentication",
        "description": "Authentication failure log entries",
        "count": len(failures),
        "evidence": failures
    })

services = data["failed_services"]["output"].strip()

if services and data["failed_services"]["ok"]:
    findings.append({
        "severity": "MEDIUM",
        "source": "systemd",
        "description": "Failed system services",
        "evidence": services
    })

timestamp = datetime.now().astimezone()

report = {
    "module": "WATCHDOG",
    "version": "12.0",
    "timestamp": timestamp.isoformat(),
    "sources": data,
    "findings": findings
}

filename = REPORTS / (
    "watchdog-" +
    timestamp.strftime("%Y%m%d-%H%M%S-%f") +
    ".json"
)

with filename.open("x") as file:
    json.dump(report, file, indent=2)

print("-" * 48)
print("Sources checked:", len(data))
print("Collection errors:", sum(
    not item["ok"] for item in data.values()
))
print("Findings:", len(findings))

for finding in findings:
    print(
        f"[{finding['severity']}] "
        f"{finding['description']}"
    )

print("Report saved:", filename)
print("Findings require analyst verification.")
print("WATCHDOG SCAN COMPLETE")
