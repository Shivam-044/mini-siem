import contextlib
import io
import unittest

import detector
from utils import extract_ip


class ExtractIpTests(unittest.TestCase):
    def test_extracts_valid_ipv4(self):
        self.assertEqual(
            extract_ip("Failed password from 203.0.113.10 port 22"),
            "203.0.113.10",
        )

    def test_rejects_out_of_range_octet(self):
        self.assertIsNone(extract_ip("Failed password from 999.0.0.1"))

    def test_skips_invalid_candidate_and_finds_later_valid_ip(self):
        self.assertEqual(
            extract_ip("Invalid source 999.0.0.1; actual source 203.0.113.10"),
            "203.0.113.10",
        )

    def test_returns_none_without_ipv4(self):
        self.assertIsNone(extract_ip("authentication failed"))


class DetectionTests(unittest.TestCase):
    def setUp(self):
        detector.failed_attempts.clear()

    def test_alerts_once_when_threshold_is_reached(self):
        output = io.StringIO()
        event = "Failed password for demo from 203.0.113.10 port 22 ssh2"

        with contextlib.redirect_stdout(output):
            for _ in range(detector.THRESHOLD + 1):
                detector.analyze(event)

        self.assertEqual(
            output.getvalue().count("ALERT: Suspicious activity"),
            1,
        )
        self.assertEqual(
            detector.failed_attempts["203.0.113.10"],
            detector.THRESHOLD + 1,
        )

    def test_ignores_unrelated_log_lines(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            detector.analyze("Accepted password for demo from 203.0.113.10")

        self.assertEqual(output.getvalue(), "")
        self.assertEqual(detector.failed_attempts, {})


if __name__ == "__main__":
    unittest.main()
