# Mini-SIEM & Log Analyzer

[![Tests](https://github.com/Shivam-044/mini-siem/actions/workflows/tests.yml/badge.svg)](https://github.com/Shivam-044/mini-siem/actions/workflows/tests.yml)

A small Python command-line security project that monitors SSH-style authentication logs, validates source IPv4 addresses, counts failed-login events per address, and reports a threshold alert.

> **Scope:** This is an educational, single-host log-monitoring tool. It is not a production SIEM: it does not provide centralized ingestion, a rolling detection window, persistent event storage, a dashboard, or automated response.

## Features

- Follow a local text log as new lines are appended.
- Replay an existing log file once for testing and demonstrations.
- Recognize `Failed password` and `Invalid user` messages (case-insensitive).
- Extract and validate IPv4 addresses with Python's standard library.
- Keep independent per-IP counters inside a detection-engine instance.
- Emit one threshold alert per IP during a monitor session.
- Configure the log path, threshold, and polling interval from the CLI.
- Run on Python's standard library; no third-party packages are required.

## Requirements

- Python 3.11 or newer.
- A readable text log containing SSH-style authentication messages.

## Quick start

```bash
git clone https://github.com/Shivam-044/mini-siem.git
cd mini-siem
```

Create an empty log file.

**Windows PowerShell**

```powershell
New-Item -ItemType File -Path logs.txt -Force | Out-Null
Clear-Content logs.txt
```

**macOS / Linux**

```bash
: > logs.txt
```

Start following the file (the default behavior begins at the current end):

```bash
python main.py
```

In a second terminal, append the included sample authentication events.

**Windows PowerShell**

```powershell
Get-Content examples/sample_auth.log | Add-Content logs.txt
```

**macoS / Linux**

```bash
cat examples/sample_auth.log >> logs.txt
```

The third supported failure from `192.168.1.10` reaches the default threshold and triggers an alert.

## CLI usage

```text
python main.py [--log-file PATH] [--threshold N] [--poll-interval SECONDS] [--from-start] [--once]
```

| Option | Default | Description |
|---|---:|---|
| `--log-file PATH` | `logs.txt` | File to read and monitor. |
| `--threshold N` | `3` | Failed events from one IP required to alert; must be positive. |
| `--poll-interval SECONDS` | `0.1` | Delay between checks when waiting for new lines; must be positive. |
| `--from-start` | Off | Process existing lines before following new entries. |
| `--once` | Off | Analyze the current file contents and exit instead of following it. |

Examples:

```bash
# Monitor a chosen file with a threshold of five events
python main.py --log-file /var/log/auth.log --threshold 5

# Replay the included sample file without waiting for new events
python main.py --log-file examples/sample_auth.log --threshold 3 --once

# Process existing content, then continue following the file
python main.py --from-start
```

## Detection behavior

For each supported failure line, Mini-SIEM extracts the first valid IPv4 address and increments that address's counter. When the counter first reaches the configured threshold, it emits an alert. Further failures from that IP continue to be counted but do not repeat the threshold alert during that process session.

Counters are cumulative for the process lifetime. They are not reset by a time window, and they are not written to disk.

## Run tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on Python 3.11 and 3.13 for pushes to `main` and pull requests targeting `main`.

## Project structure

```text
mini-siem/
├── .github/workflows/tests.yml
├── examples/sample_auth.log
├── tests/
│   ├── test_cli.py
│   ├── test_detection.py
│   └── test_monitor.py
├── detector.py      # Stateful, per-session detection engine
├── main.py          # CLI and output formatting
├── monitor.py       # File-following generator
├── utils.py         # IPv4 extraction and event classification
└── README.md
```

## Limitations

- IPv4 only; IPv6 addresses are not detected.
- Only `Failed password` and `Invalid user` message patterns are supported; this is not a complete SSH/syslog parser.
- The counter has no rolling time window, persistence, or deduplication.
- One local file is monitored. Log rotation, file replacement, and remote log ingestion are not handled.
- The tool reports events; it does not block addresses, change firewall rules, or take other response actions.
