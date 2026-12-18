# Nexus CLI
Python 3.11+; Kali Linux with iproute2 (ss), optionally systemd. No pip dependencies. Run from this directory. Local authorized lab only.

## Phantom Blue
python3 phantom.py snapshot
python3 phantom.py history
python3 phantom.py snapshot
python3 phantom.py compare

## Ghostprint
mkdir -p lab
printf 'approved=true\n' > lab/config.txt
python3 ghostprint.py baseline
printf 'approved=false\n' > lab/config.txt
python3 ghostprint.py check

Baseline replacement requires --replace. Store trusted baselines separately for real deployments. This prototype does not provide tamper resistance, continuous monitoring, ML, packet capture or automated remediation. Snapshot comparisons are observations, not proof of attacks. Listener output can vary due to normal system activity.
# PROJECT NEXUS

## Modular Cybersecurity Multitool

PROJECT NEXUS is a Python-based cybersecurity
platform developed for authorized security
monitoring, auditing and incident management.

## Core Modules

- APEX: Security incident management
- WATCHDOG: Live system security monitoring
- FUSION: Security findings integration
- CHRONUS: Automated security monitoring
- GUARDIAN: System security auditing

## Development Environment

- Kali Linux
- Python 3
- SQLite
- Git

## Project Status

Active development and laboratory testing.

## Future Development

- Unified command center
- Network security diagnostics
- AI model security auditing
- Portable hardware integration
- Graphical user interface

## Authorized Use

Designed for defensive cybersecurity,
education and authorized security testing.
