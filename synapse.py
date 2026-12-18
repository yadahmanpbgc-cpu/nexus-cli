
import json
import hashlib
import sqlite3
from pathlib import Path
from datetime import datetime
import apex

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"


def timestamp():
    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )


def initialize():
    apex.initialize()

    with apex.connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS synapse_history (
                fingerprint TEXT PRIMARY KEY,
                incident_id INTEGER NOT NULL,
                imported TEXT NOT NULL,
                FOREIGN KEY (incident_id)
                    REFERENCES incidents(id)
            )
        """)


def fingerprint(source, finding):
    data = json.dumps(
        [source.upper(), finding.strip()],
        separators=(",", ":")
    )

    return hashlib.sha256(
        data.encode()
    ).hexdigest()


def import_finding(source, severity, finding, reference):
    source = source.strip().upper()
    severity = severity.strip().upper()
    finding = finding.strip()

    if severity not in ("LOW", "MEDIUM", "HIGH"):
        raise ValueError("Invalid severity")

    if not source or not finding or not reference:
        raise ValueError("Missing required fields")

    key = fingerprint(source, finding)

    with apex.connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        existing = conn.execute("""
            SELECT incident_id
            FROM synapse_history
            WHERE fingerprint = ?
        """, (key,)).fetchone()

        if existing:
            print("[DUPLICATE]", finding)
            return False

        cursor = conn.execute("""
            INSERT INTO incidents
            (created, source, severity, description)
            VALUES (?, ?, ?, ?)
        """, (
            timestamp(),
            source,
            severity,
            finding
        ))

        incident_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO evidence
            (incident_id, created, reference)
            VALUES (?, ?, ?)
        """, (
            incident_id,
            timestamp(),
            reference
        ))

        conn.execute("""
            INSERT INTO synapse_history
            (fingerprint, incident_id, imported)
            VALUES (?, ?, ?)
        """, (
            key,
            incident_id,
            timestamp()
        ))

    print("[NEW INCIDENT]", incident_id, finding)
    return True


def scan_reports():
    created = 0
    duplicates = 0
    errors = 0

    for path in sorted(REPORTS.glob("synapse-input-*.json")):
        try:
            data = json.loads(
                path.read_text(encoding="utf-8")
            )

            if not isinstance(data, list):
                raise ValueError("Expected a list")

            for item in data:
                if not isinstance(item, dict):
                    raise ValueError("Invalid finding")

                result = import_finding(
                    item["source"],
                    item["severity"],
                    item["finding"],
                    str(path.relative_to(BASE))
                )

                if result:
                    created += 1
                else:
                    duplicates += 1

        except (
            OSError, ValueError, KeyError,
            TypeError, AttributeError, sqlite3.Error
        ) as error:
            errors += 1
            print("[ERROR]", path.name, error)

    print("\nCORRELATION SUMMARY")
    print("New incidents:", created)
    print("Duplicates skipped:", duplicates)
    print("Import errors:", errors)
    print("Analyst review required.")


def main():
    initialize()

    print("=" * 45)
    print("NEXUS V11.0 SYNAPSE")
    print("SECURITY CORRELATION ENGINE")
    print("=" * 45)

    scan_reports()


if __name__ == "__main__":
    main()

