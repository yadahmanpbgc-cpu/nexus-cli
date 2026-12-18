
import sqlite3
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
DB = BASE / "database" / "nexus.db"

DB.parent.mkdir(parents=True, exist_ok=True)


def connect():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created TEXT NOT NULL,
            source TEXT NOT NULL,
            severity TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'OPEN'
        );

        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            created TEXT NOT NULL,
            reference TEXT NOT NULL,
            FOREIGN KEY (incident_id)
                REFERENCES incidents(id)
        );
        """)


def timestamp():
    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )


def create_incident():
    source = input("Source module: ").strip()
    severity = input(
        "Severity (LOW/MEDIUM/HIGH): "
    ).strip().upper()
    description = input("Description: ").strip()

    if severity not in ("LOW", "MEDIUM", "HIGH"):
        print("Invalid severity.")
        return

    if not source or not description:
        print("Required fields missing.")
        return

    with connect() as conn:
        cursor = conn.execute("""
            INSERT INTO incidents
            (created, source, severity, description)
            VALUES (?, ?, ?, ?)
        """, (timestamp(), source,
              severity, description))

        print("Incident created:", cursor.lastrowid)


def list_incidents():
    with connect() as conn:
        rows = conn.execute("""
            SELECT id, source, severity,
                   status, description
            FROM incidents
            ORDER BY id DESC
        """).fetchall()

    if not rows:
        print("No incidents recorded.")
        return

    for row in rows:
        print(*row, sep=" | ")


def add_evidence():
    incident_id = int(input("Incident ID: "))
    reference = input("Evidence reference: ").strip()

    if not reference:
        print("Reference required.")
        return

    with connect() as conn:
        conn.execute("""
            INSERT INTO evidence
            (incident_id, created, reference)
            VALUES (?, ?, ?)
        """, (incident_id, timestamp(), reference))

    print("Evidence reference recorded.")


def view_evidence():
    incident_id = int(input("Incident ID: "))

    with connect() as conn:
        rows = conn.execute("""
            SELECT id, created, reference
            FROM evidence
            WHERE incident_id = ?
        """, (incident_id,)).fetchall()

    if not rows:
        print("No evidence references found.")

    for row in rows:
        print(*row, sep=" | ")


def close_incident():
    incident_id = int(input("Incident ID: "))

    with connect() as conn:
        cursor = conn.execute("""
            UPDATE incidents
            SET status = 'CLOSED'
            WHERE id = ? AND status = 'OPEN'
        """, (incident_id,))

        if cursor.rowcount:
            print("Incident closed.")
        else:
            print("No matching open incident.")


def main():
    initialize()

    while True:
        print("\n" + "=" * 42)
        print("NEXUS V10.0 APEX")
        print("SECURITY INCIDENT COMMAND")
        print("=" * 42)
        print("1. Create incident")
        print("2. View incidents")
        print("3. Record evidence reference")
        print("4. View evidence references")
        print("5. Close incident")
        print("0. Exit APEX")

        choice = input("\nSelect operation: ")

        actions = {
            "1": create_incident,
            "2": list_incidents,
            "3": add_evidence,
            "4": view_evidence,
            "5": close_incident
        }

        if choice == "0":
            print("APEX OFFLINE")
            break

        try:
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid selection.")
        except (ValueError, sqlite3.Error) as error:
            print("Operation failed:", error)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAPEX OFFLINE")
