# Mini-SIEM & Log Analyzer

[![Tests](https://github.com/Shivam-044/mini-siem/actions/workflows/tests.yml/badge.svg)](https://github.com/Shivam-044/mini-siem/actions/workflows/tests.yml)

A lightweight Python command-line tool that follows a local log file and detects repeated SSH-style failed-login events. It extracts valid IPv4 addresses, counts failed attempts per address, and raises a threshold alert.

> **Project scope:** Mini-SIEM is an educational log-monitoring project, not a production SIEM. It does not provide centralized collection, a dashboard, GeoIP enrichment, persistent storage, or incident-response automation.

## Features

- Follow new lines appended to a local log file.
- Detect `Failed password` and `Invalid user` events.
- Extract and validate IPv4 addresses.
- Maintain an in-memory failed-attempt counter for each IP address.
- Print one alert when an IP reaches the configured threshold.
- Use only the Python standard library.

## Requirements

- Python 3.8 or newer.
- A readable text log containing SSH-style authentication messages.

## Quick start

Clone the repository:

```bash
git clone https://github.com/Shivam-044/mini-siem.git
cd mini-siem
```

Create an empty local log file.

**Windows PowerShell**
```powershell
New-Item -ItemType File -Path logs.txt -Force | Out-Null
Clear-Content logs.txt
```

**macOS / Linux**
```bash
: > logs.txt
```

Start the monitor:

```bash
python main.py
```

The monitor starts at the current end of `logs.txt` and waits for new entries. In a second terminal, append the included sample events.

**Windows PowerShell**
```powershell
Get-Content examples/sample_auth.log | Add-Content logs.txt
```

**macOS / Linux**
```bash
cat examples/sample_auth.log >> logs.txt
```

The third failed-login event from `192.168.1.10` reaches the default threshold and triggers an alert.

## Example output

```text
[!] Failed login from 192.168.1.10 (Attempts: 1)
[!] Failed login from 192.168.1.10 (Attempts: 2)
[!] Failed login from 192.168.1.10 (Attempts: 3)

🚨 ALERT: Suspicious activity detected from 192.168.1.10 🚨
```

## Configuration

The detection threshold is currently set by `THRESHOLD` in `detector.py` (default: `3`). The monitored file is `logs.txt`, opened by `main.py`.

## Run tests

Run the standard-library test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same test command on pushes to `main` and on pull requests targeting `main`.

## Project structure

```text
mini-siem/
├── .github/
│   └── workflows/
│       └── tests.yml          # Automated test workflow
├── examples/
│   └── sample_auth.log        # Sample SSH authentication events
├── tests/
│   ├── test_detection.py      # IP validation and detection tests
│   └── test_monitor.py        # File-following tests
├── detector.py                # Failed-login counting and alerting
├── main.py                    # Application entry point
├── monitor.py                 # Log-file follower
├── utils.py                   # IPv4 extraction and validation
├── .gitignore
└── README.md
```

## Current limitations

- IPv4 addresses only; IPv6 is not supported.
- Counters are in memory and cumulative for the process lifetime. They reset when the program restarts and do not use a rolling time window.
- Detection relies on matching message text and does not parse every syslog format.
- The monitor follows one local file and does not automatically handle log rotation or file replacement.
- Events and alerts are not persisted, and there is no remote log ingestion.

## Planned improvements

- Add structured log parsing and configurable detection rules.
- Introduce time-window-based thresholds.
- Handle log rotation and file replacement.
- Persist events and alert history.
- Add IPv6 support and configurable log sources.
