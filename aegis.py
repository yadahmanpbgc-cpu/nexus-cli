
#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime
import hashlib
import json
import struct

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"

MODELS.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

RISKY = {
    ".pkl", ".pickle", ".pt",
    ".pth", ".bin", ".joblib",
    ".py", ".sh", ".so"
}

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(
            lambda: file.read(65536), b""
        ):
            digest.update(block)
    return digest.hexdigest()

def inspect_header(path):
    with path.open("rb") as file:
        prefix = file.read(8)

        if len(prefix) != 8:
            return False

        size = struct.unpack("<Q", prefix)[0]

        if not 2 <= size <= 1000000:
            return False

        if size > path.stat().st_size - 8:
            return False

        try:
            header = json.loads(file.read(size))
            return isinstance(header, dict)
        except (ValueError, UnicodeError):
            return False

def scan(path):
    flags = []
    suffix = path.suffix.lower()

    if path.stat().st_size == 0:
        flags.append("Empty artifact")

    if suffix in RISKY:
        flags.append(
            "Potentially unsafe artifact format"
        )

    elif suffix == ".safetensors":
        if not inspect_header(path):
            flags.append(
                "Invalid or unsupported header"
            )

    elif suffix == ".json":
        if path.stat().st_size > 1000000:
            flags.append("JSON exceeds scan limit")
        else:
            try:
                data = json.loads(path.read_text())
                if not isinstance(data, dict):
                    flags.append(
                        "Unexpected config structure"
                    )
                elif data.get("trust_remote_code"):
                    flags.append(
                        "Remote code trust enabled"
                    )
            except (ValueError, UnicodeError):
                flags.append("Invalid JSON")

    else:
        flags.append("Unrecognized artifact format")

    return {
        "file": path.name,
        "size": path.stat().st_size,
        "sha256": sha256(path),
        "status": (
            "REVIEW REQUIRED" if flags
            else "BASIC CHECKS PASSED"
        ),
        "findings": flags
    }

results = []

print("=" * 45)
print("NEXUS V6.0 AEGIS")
print("AI MODEL SECURITY SCANNER")
print("=" * 45)

for path in sorted(MODELS.iterdir()):

    if path.is_symlink():
        print(f"SKIPPED SYMLINK: {path.name}")
        continue

    if not path.is_file():
        continue

    try:
        result = scan(path)
    except OSError as error:
        result = {
            "file": path.name,
            "status": "REVIEW REQUIRED",
            "findings": [str(error)]
        }

    results.append(result)

    print(f"\nArtifact: {path.name}")
    print(f"Status: {result['status']}")
    print(f"SHA256: {result.get('sha256', 'N/A')}")

    for finding in result["findings"]:
        print(f"WARNING: {finding}")

flagged = sum(
    r["status"] == "REVIEW REQUIRED"
    for r in results
)

print("\nSCAN SUMMARY")
print(f"Artifacts scanned: {len(results)}")
print(f"Flagged: {flagged}")
print(f"Basic checks passed: {len(results)-flagged}")

now = datetime.now().astimezone()

report = {
    "engine": "NEXUS V6.0 AEGIS",
    "timestamp": now.isoformat(),
    "scanned": len(results),
    "flagged": flagged,
    "results": results,
    "disclaimer": (
        "Basic static inspection only. "
        "Passing does not establish model safety."
    )
}

destination = REPORTS / (
    now.strftime("aegis-%Y%m%d-%H%M%S-%f")
    + ".json"
)

destination.write_text(
    json.dumps(report, indent=4)
)

print(f"\nReport saved: {destination}")
