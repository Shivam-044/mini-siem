import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from main import main


class CliTests(unittest.TestCase):
    def test_once_mode_replays_log_and_uses_custom_threshold(self):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "auth.log"
            log_path.write_text(
                "Failed password for demo from 203.0.113.10 port 22\n"
                "Invalid user guest from 203.0.113.10 port 22\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = main(["--log-file", str(log_path), "--threshold", "2", "--once"])

        self.assertEqual(result, 0)
        self.assertIn("Attempts: 1", output.getvalue())
        self.assertIn("Attempts: 2", output.getvalue())
        self.assertIn("reached the failed-login threshold (2)", output.getvalue())

    def test_once_mode_ignores_successful_authentication(self):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "auth.log"
            log_path.write_text(
                "Accepted password for demo from 203.0.113.10 port 22\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = main(["--log-file", str(log_path), "--once"])

        self.assertEqual(result, 0)
        self.assertNotIn("Failed login", output.getvalue())
        self.assertNotIn("ALERT:", output.getvalue())

    def test_rejects_invalid_threshold_argument(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                main(["--threshold", "0", "--once"])
        self.assertEqual(raised.exception.code, 2)

    def test_rejects_non_finite_poll_interval(self):
        for value in ("nan", "inf", "0"):
            with self.subTest(value=value):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as raised:
                        main(["--poll-interval", value, "--once"])
                self.assertEqual(raised.exception.code, 2)

    def test_reports_unreadable_log_path_cleanly(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                with self.assertRaises(SystemExit) as raised:
                    main(["--log-file", directory, "--once"])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("unable to read log file", output.getvalue())


if __name__ == "__main__":
    unittest.main()
