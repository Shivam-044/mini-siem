# Mini-SIEM & Log Analyzer

A small Python command-line project that follows a log file and highlights repeated failed-login events. It extracts IPv4 addresses from matching log entries, counts attempts per address, and prints an alert when an address reaches the configured threshold.

> **Scope:** This is a learning project for local log monitoring. It is not a production SIEM, does not provide a web dashboard or GeoIP enrichment, and does not replace centralized log collection or incident-response tooling.

## Features

- Follow new lines appended to a log file.
- Detect `Failed password` and `Invalid user` messages.
- Extract and validate IPv4 addresses.
- Maintain an in-memory failed-attempt counter per IP.
- Print one threshold alert when an IP reaches the configured limit.
- Run using only the Python standard library.

## Requirements

- Python 3.8 or newer.
- A readable log file containing SSH-style authentication messages.

## Run locally

Clone the repository and open its directory:

```bash
git clone https://github.com/Shivam-044/mini-siem.git
cd mini-siem
```

Create an empty local `logs.txt` file (it is not included with the source):

```powershell
New-Item -ItemType File -Path logs.txt -Force
```

On macOS or Linux, use `touch logs.txt` instead.

Start the monitor:

```bash
python main.py
```

The monitor starts at the current end of `logs.txt` and processes new lines as they are appended. In a second PowerShell terminal, append three sample events to trigger the default threshold alert:

```powershell
1..3 | ForEach-Object {
    "Failed password for invalid user demo from 203.0.113.10 port 2222 ssh2" |
        Add-Content logs.txt
}
```

On macOS or Linux, append the same event three times with:

```bash
for i in 1 2 3; do
    echo "Failed password for invalid user demo from 203.0.113.10 port 2222 ssh2" >> logs.txt
done
```

## Configuration

The alert threshold is currently defined by `THRESHOLD` in `detector.py` (default: `3`). The log path is `logs.txt`, opened by `main.py`.

## Project structure

```text
mini-siem/
├── main.py       # Opens the log file and starts the monitor
├── monitor.py    # Follows appended log lines
├── detector.py   # Counts failed-login events and raises threshold alerts
├── utils.py      # Extracts and validates IPv4 addresses
├── tests/        # Unit tests for detection and file-following helpers
└── README.md
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Current limitations

- Supports IPv4 extraction only.
- Counts are held in memory and reset when the process restarts; there is no rolling time window, so counts are cumulative for the lifetime of the process.
- Detection is based on message text and a fixed threshold; it does not parse every syslog format.
- The monitor follows one local file and does not rotate/reopen it automatically.
- No dashboard, GeoIP lookup, alert persistence, or remote log ingestion is implemented.

## Future improvements

- Add structured log parsing, configurable detection rules, and time-window-based thresholds.
- Handle log rotation and recover safely from file replacement.
- Persist events and alert state.
- Add IPv6 support and configurable log sources.
