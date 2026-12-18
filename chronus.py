
import os
import sys
import time
import subprocess
import logging
import fcntl
from pathlib import Path
from logging.handlers import RotatingFileHandler

os.umask(0o077)

BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs"
LOGS.mkdir(exist_ok=True)

INTERVAL = 300

handler = RotatingFileHandler(
    LOGS / "chronos.log",
    maxBytes=1000000,
    backupCount=5
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        handler,
        logging.StreamHandler()
    ]
)

def scan():
    logging.info("Starting FUSION security scan")

    try:
        result = subprocess.run(
            [sys.executable, str(BASE / "fusion.py")],
            cwd=BASE,
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.stdout:
            logging.info(result.stdout.strip())

        if result.stderr:
            logging.warning(result.stderr.strip())

        if result.returncode == 0:
            logging.info("Scan execution complete")
        else:
            logging.error(
                "Scan failed: %s", result.returncode
            )

    except subprocess.TimeoutExpired:
        logging.error("Security scan timed out")

    except Exception:
        logging.exception("Scan execution error")


def main():
    with (LOGS / "chronos.lock").open("a") as lock:
        try:
            fcntl.flock(
                lock,
                fcntl.LOCK_EX | fcntl.LOCK_NB
            )
        except BlockingIOError:
            sys.exit("CHRONUS is already running")

        print("=" * 48)
        print("NEXUS V14.0 CHRONUS")
        print("AUTOMATED SECURITY MONITORING")
        print("=" * 48)

        logging.info("CHRONUS ONLINE")

        try:
            while True:
                scan()
                logging.info(
                    "Next scan in %s seconds", INTERVAL
                )
                time.sleep(INTERVAL)

        except KeyboardInterrupt:
            logging.info("CHRONUS OFFLINE")


if __name__ == "__main__":
    main()
