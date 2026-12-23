import io
import unittest
from unittest.mock import patch

from monitor import follow


class FollowTests(unittest.TestCase):
    def test_waits_before_retrying_at_end_of_file(self):
        class FakeLog:
            def __init__(self):
                self.lines = iter(["", "new event\\n"])

            def seek(self, offset, whence):
                self.asserted_seek = (offset, whence)

            def readline(self):
                return next(self.lines)

        logfile = FakeLog()
        with patch("monitor.time.sleep") as sleep:
            line = next(follow(logfile))

        self.assertEqual(line, "new event\\n")
        sleep.assert_called_once_with(0.1)
        self.assertEqual(logfile.asserted_seek, (0, 2))

    def test_rejects_zero_or_negative_poll_interval(self):
        for interval in (0, -0.1):
            with self.subTest(interval=interval):
                with self.assertRaises(ValueError):
                    next(follow(io.StringIO(""), poll_interval=interval))


if __name__ == "__main__":
    unittest.main()
