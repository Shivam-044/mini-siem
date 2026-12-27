import unittest

from detector import DetectionEngine
from utils import extract_ip, is_failed_login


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


class FailedLoginClassificationTests(unittest.TestCase):
    def test_recognizes_supported_events_case_insensitively(self):
        self.assertTrue(is_failed_login("Failed password for user"))
        self.assertTrue(is_failed_login("Invalid user guest from host"))
        self.assertTrue(is_failed_login("failed PASSWORD for root"))

    def test_ignores_successful_and_unrelated_events(self):
        self.assertFalse(is_failed_login("Accepted password for user"))
        self.assertFalse(is_failed_login("Connection closed by authenticating user"))


class DetectionEngineTests(unittest.TestCase):
    def test_alerts_once_when_threshold_is_reached(self):
        engine = DetectionEngine(threshold=3)
        event = "Failed password for demo from 203.0.113.10 port 22 ssh2"

        results = [engine.analyze(event) for _ in range(5)]

        self.assertEqual([item.attempts for item in results], [1, 2, 3, 4, 5])
        self.assertEqual(
            sum(item.threshold_reached for item in results),
            1,
        )

    def test_counts_each_ip_independently(self):
        engine = DetectionEngine(threshold=2)
        first = engine.analyze("Failed password from 203.0.113.10")
        second = engine.analyze("Invalid user guest from 198.51.100.8")

        self.assertEqual(first.attempts, 1)
        self.assertEqual(second.attempts, 1)
        self.assertFalse(first.threshold_reached)
        self.assertFalse(second.threshold_reached)

    def test_separate_engines_do_not_share_state(self):
        line = "Failed password from 203.0.113.10"
        first = DetectionEngine(threshold=1)
        second = DetectionEngine(threshold=1)

        self.assertTrue(first.analyze(line).threshold_reached)
        self.assertTrue(second.analyze(line).threshold_reached)

    def test_ignores_unrelated_or_unaddressable_lines(self):
        engine = DetectionEngine()
        self.assertIsNone(engine.analyze("Accepted password from 203.0.113.10"))
        self.assertIsNone(engine.analyze("Failed password from 999.0.0.1"))
        self.assertEqual(engine.failed_attempts, {})

    def test_rejects_invalid_threshold(self):
        for threshold in (0, -1, True, 1.5):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    DetectionEngine(threshold=threshold)


if __name__ == "__main__":
    unittest.main()
