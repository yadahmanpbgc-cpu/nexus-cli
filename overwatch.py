
#!/usr/bin/env python3

from pathlib import Path
import subprocess
import sys
import platform
import shutil

ROOT = Path(__file__).resolve().parent

MODULES = {
    "1": ("Network snapshot",
          "phantom.py", "snapshot"),
    "2": ("Network history",
          "phantom.py", "history"),
    "3": ("Compare network changes",
          "phantom.py", "compare"),
    "4": ("Create file baseline",
          "ghostprint.py", "baseline"),
    "5": ("Check file integrity",
          "ghostprint.py", "check"),
    "6": ("SENTINEL monitoring",
          "sentinel.py"),
    "7": ("ORACLE security report",
          "oracle.py"),
    "8": ("CORTEX behavioral analysis",
          "cortex.py"),
    "9": ("AEGIS model security scan",
          "aegis.py")
}

def run_module(script, *args):

    path = ROOT / script

    if not path.is_file():
        print(f"ERROR: Missing {script}")
        return False

    try:
        result = subprocess.run(
            [sys.executable, str(path), *args],
            cwd=ROOT
        )
        return result.returncode == 0

    except KeyboardInterrupt:
        print("\nModule interrupted.")
        return False

    except OSError as error:
        print(f"ERROR: {error}")
        return False

def system_status():

    print("\nSYSTEM STATUS")
    print("=" * 45)
    print(f"OS: {platform.system()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {platform.python_version()}")

    disk = shutil.disk_usage(ROOT)
    print(f"Free disk: {disk.free / 2**30:.2f} GB")

    scripts = [
        "phantom.py",
        "ghostprint.py",
        "sentinel.py",
        "oracle.py",
        "cortex.py",
        "aegis.py"
    ]

    for script in scripts:
        status = (
            "PRESENT"
            if (ROOT / script).is_file()
            else "MISSING"
        )
        print(f"{script}: {status}")

def view_reports():

    reports = ROOT / "reports"

    if not reports.exists():
        print("No reports directory.")
        return

    files = sorted(
        p for p in reports.iterdir()
        if p.is_file()
    )

    print("\nSECURITY REPORTS")
    print("=" * 45)

    for path in files:
        print(
            f"{path.name} "
            f"({path.stat().st_size} bytes)"
        )

def full_scan():

    print("\nSTARTING DEFENSIVE AUDIT")

    tasks = [
        ("phantom.py", "snapshot"),
        ("phantom.py", "compare"),
        ("ghostprint.py", "check"),
        ("oracle.py",),
        ("cortex.py",),
        ("aegis.py",)
    ]

    failures = 0

    for task in tasks:
        print(f"\nRunning {task[0]}")
        if not run_module(*task):
            failures += 1

    print("\nAUDIT FINISHED")
    print(f"Module failures: {failures}")
    print("Review all findings manually.")

def menu():

    while True:

        print("\n" + "=" * 45)
        print("    PROJECT NEXUS V7.0")
        print("    OVERWATCH CYBER DEFENSE")
        print("=" * 45)

        for key, module in MODULES.items():
            print(f"{key}. {module[0]}")

        print("10. System status")
        print("11. View security reports")
        print("12. Run defensive audit")
        print("0. Exit OVERWATCH")

        choice = input(
            "\nSelect operation: "
        ).strip()

        if choice == "0":
            print("OVERWATCH OFFLINE")
            break

        elif choice in MODULES:

            if choice == "4":
                confirm = input(
                    "Replace trusted baseline? "
                    "[y/N]: "
                ).lower()

                if confirm != "y":
                    continue

            run_module(*MODULES[choice][1:])

        elif choice == "10":
            system_status()

        elif choice == "11":
            view_reports()

        elif choice == "12":
            full_scan()

        else:
            print("Invalid selection.")

        input("\nPress Return to continue...")

if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nOVERWATCH OFFLINE")
