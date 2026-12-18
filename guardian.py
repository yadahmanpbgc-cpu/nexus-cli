
#!/usr/bin/env python3

import os
import json
import stat
import socket
import subprocess
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

findings = []


def record(check, status, detail):
    findings.append({
        "check": check,
        "status": status,
        "detail": detail
    })
    print(f"[{status}] {check}: {detail}")


def run(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30
        )
        return (
            result.returncode,
            result.stdout.strip(),
            result.stderr.strip()
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return -1, "", str(error)


def check_firewall():
    code, output, error = run(
        ["nft", "list", "ruleset"]
    )

    if code != 0:
        record("Firewall", "UNKNOWN",
               error or "Unable to inspect rules")
    elif not output:
        record("Firewall", "REVIEW",
               "No nftables rules visible")
    else:
        record("Firewall", "REVIEW",
               "Rules present; verify policy")
        

def check_ssh():
    code, output, error = run(["sshd", "-T"])

    if code != 0:
        record("SSH", "UNKNOWN",
               error or "Configuration unavailable")
        return

    settings = dict(
        line.split(None, 1)
        for line in output.splitlines()
        if len(line.split(None, 1)) == 2
    )

    for key in [
        "permitrootlogin",
        "passwordauthentication",
        "permitemptypasswords"
    ]:
        value = settings.get(key, "unknown")

        if value == "unknown":
            status = "UNKNOWN"
        elif key == "permitemptypasswords" and value == "yes":
            status = "HIGH"
        elif value == "no":
            status = "PASS"
        else:
            status = "REVIEW"

        record("SSH " + key, status, value)


def check_permissions():
    files = {
        "/etc/passwd": 0o644,
        "/etc/shadow": 0o640,
        "/etc/sudoers": 0o440
    }

    for name, allowed in files.items():
        try:
            mode = stat.S_IMODE(os.stat(name).st_mode)
            excessive = mode & ~allowed

            record(
                name,
                "REVIEW" if excessive else "PASS",
                f"Permissions: {oct(mode)}"
            )

        except OSError as error:
            record(name, "UNKNOWN", str(error))


def check_kernel():
    settings = {
        "kernel.randomize_va_space": "2",
        "net.ipv4.conf.all.accept_redirects": "0",
        "net.ipv4.conf.all.send_redirects": "0",
        "kernel.kptr_restrict": "2",
        "kernel.dmesg_restrict": "1"
    }

    for key, expected in settings.items():
        code, output, error = run(
            ["sysctl", "-n", key]
        )

        if code != 0:
            record(key, "UNKNOWN", error)
        else:
            record(
                key,
                "PASS" if output == expected else "REVIEW",
                f"Current={output}, target={expected}"
            )


def check_updates():
    code, output, error = run(
        ["apt", "list", "--upgradable"]
    )

    if code != 0:
        record("Package updates", "UNKNOWN", error)
        return

    packages = [
        line for line in output.splitlines()
        if "/" in line
    ]

    record(
        "Package updates",
        "REVIEW" if packages else "INFO",
        f"{len(packages)} upgrades in local package cache"
    )


def check_listeners():
    code, output, error = run(["ss", "-lntu"])

    if code != 0:
        record("Listening ports", "UNKNOWN", error)
    else:
        record("Listening ports", "REVIEW", output)


def main():
    print("=" * 50)
    print("NEXUS V15.0 GUARDIAN")
    print("LIVE SECURITY CONFIGURATION AUDITOR")
    print("=" * 50)

    check_firewall()
    check_ssh()
    check_permissions()
    check_kernel()
    check_updates()
    check_listeners()

    summary = {
        status: sum(
            item["status"] == status
            for item in findings
        )
        for status in [
            "PASS", "INFO", "REVIEW", "HIGH", "UNKNOWN"
        ]
    }

    now = datetime.now(timezone.utc)

    report = {
        "module": "GUARDIAN",
        "version": "15.0",
        "hostname": socket.gethostname(),
        "timestamp": now.isoformat(),
        "summary": summary,
        "findings": findings
    }

    filename = REPORTS / (
        "guardian-" +
        now.strftime("%Y%m%d-%H%M%S-%f") +
        ".json"
    )

    with filename.open("x") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 50)
    print("GUARDIAN AUDIT SUMMARY")

    for status, count in summary.items():
        print(f"{status}: {count}")

    print(f"\nReport saved: {filename}")
    print("Analyst verification required.")
    print("No system settings modified.")
    print("GUARDIAN SCAN COMPLETE")


if __name__ == "__main__":
    main()
