import argparse
import math
from pathlib import Path

from detector import DetectionEngine
from monitor import follow


def positive_int(value):
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return parsed


def positive_float(value):
    try:
        parsed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a number") from exc
    if not math.isfinite(parsed) or parsed <= 0:
        raise argparse.ArgumentTypeError("must be a finite number greater than zero")
    return parsed


def build_parser():
    parser = argparse.ArgumentParser(
        description:"Monitor SSH-style authentication logs for repeated failures."
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("logs.txt"),
        help="text log file to monitor (default: logs.txt)",
    )
    parser.add_argument(
        "--threshold",
        type=positive_int,
        default=3,
        help="failed events from one IP required for an alert (default: 3)",
    )
    parser.add_argument(
        "--poll-interval",
        type=positive_float,
        default=0.1,
        help="seconds to wait between file checks (default: 0.1)",
    )
    parser.add_argument(
        "--from-start",
        action="store_true",
        help="process existing lines before following new entries",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="analyze the current file contents and exit instead of following it",
    )
    return parser


def emit_detection(engine, line):
    event = engine.analyze(line)
    if event is None:
        return

    print(f"[!] Failed login from {event.ip} (Attempts: {event.attempts})")
    if event.threshold_reached:
        print(
            f"\nALERT: {event.ip} reached the failed-login threshold "
            f"({engine.threshold}).\n"
        )


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    engine = DetectionEngine(threshold=args.threshold)

    try:
        with args.log_file.open("r", encoding="utf-8", errors="replace") as logfile:
            print(f"Mini-SIEM monitoring: {args.log_file}")
            if args.once:
                lines = logfile
            else:
                lines = follow(
                    logfile,
                    poll_interval=args.poll_interval,
                    start_at_end=not args.from_start,
                )

            for line in lines:
                emit_detection(engine, line)
    except OSError as exc:
        detail = exc.strerror or str(exc)
        parser.error(f"unable to read log file {args.log_file}: {detail}")
    except KeyboardInterrupt:
        print("\nMini-SIEM stopped.")
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
