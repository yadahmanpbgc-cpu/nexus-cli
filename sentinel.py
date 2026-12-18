
#!/usr/bin/env python3

import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "sentinel.log"
INTERVAL = 30


def record(message):
    stamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    entry = f"[{stamp}] {message}"
    print(entry, flush=True)

    with LOG.open("a", encoding="utf-8") as file:
        file.write(entry + "\n")


def execute(script, operation):
    try:
        result = subprocess.run(
            [sys.executable, str(ROOT / script), operation],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20
        )

        output = result.stdout.strip()

        if output:
            record(output)

        if result.stderr.strip():
            record(result.stderr.strip())

        if result.returncode != 0:
            record(f"[STATUS] Exit code {result.returncode}")

        return result.returncode == 0

    except (OSError, subprocess.TimeoutExpired) as error:
        record(f"[ERROR] {error}")
        return False


def monitor():
    record("NEXUS V3.0 SENTINEL ONLINE")
    record(f"Monitoring interval: {INTERVAL} seconds")

    try:
        while True:
            record("--- SECURITY CHECK ---")

            record("[PHANTOM BLUE]")

            if execute("phantom.py", "snapshot"):
                execute("phantom.py", "compare")
            else:
                record("Network snapshot failed.")

            record("[GHOSTPRINT]")
            execute("ghostprint.py", "check")

            record("Monitoring cycle completed.")
            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        record("SENTINEL OFFLINE")


if __name__ == "__main__":
    monitor()
