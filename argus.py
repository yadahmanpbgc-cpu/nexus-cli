
import hashlib
import ipaddress
import json
import subprocess
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
INTEL = BASE / "intelligence"
REPORTS = BASE / "reports"
LAB = BASE / "lab"

INTEL.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)
LAB.mkdir(exist_ok=True)

WATCHLIST = INTEL / "iocs.json"

if not WATCHLIST.exists():
    WATCHLIST.write_text(json.dumps({
        "ips": [],
        "sha256": []
    }, indent=4))

data = json.loads(WATCHLIST.read_text())
findings = []
errors = []
checked = 0

print("=" * 48)
print("NEXUS V9.0 ARGUS")
print("OFFLINE THREAT INTELLIGENCE ENGINE")
print("=" * 48)

# FILE HASH INTELLIGENCE

for file in LAB.rglob("*"):
    if file.is_symlink() or not file.is_file():
        continue

    try:
        with file.open("rb") as stream:
            digest = hashlib.file_digest(
                stream, "sha256"
            ).hexdigest()

        checked += 1

        if digest in data["sha256"]:
            findings.append({
                "type": "HASH MATCH",
                "file": str(file.relative_to(LAB)),
                "sha256": digest,
                "action": "Review file provenance"
            })
            print("[REVIEW] Hash match:", file.name)
        else:
            print("[NO MATCH]", file.name)

    except OSError as error:
        errors.append(str(error))

# NETWORK INTELLIGENCE

try:
    result = subprocess.run(
        ["ss", "-Htun", "state", "established"],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    for line in result.stdout.splitlines():
        fields = line.split()

        if len(fields) < 2:
            continue

        peer = fields[-1]
        host = peer.rsplit(":", 1)[0].strip("[]")

        try:
            address = str(ipaddress.ip_address(host))
        except ValueError:
            continue

        if address in data["ips"]:
            findings.append({
                "type": "IP MATCH",
                "address": address,
                "action": "Investigate connection"
            })
            print("[REVIEW] IP match:", address)

except (OSError, subprocess.SubprocessError) as error:
    errors.append(str(error))

# INTELLIGENCE REPORT

report = {
    "module": "ARGUS V9.0",
    "timestamp": datetime.now().astimezone().isoformat(),
    "files_checked": checked,
    "findings": findings,
    "errors": errors
}

stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
destination = REPORTS / f"argus-{stamp}.json"

destination.write_text(json.dumps(report, indent=4))

print("=" * 48)
print("Files checked:", checked)
print("IOC matches:", len(findings))
print("Scan errors:", len(errors))
print("Report saved:", destination)
print("Matches require investigation.")
print("No match does not guarantee safety.")
