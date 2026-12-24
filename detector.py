from collections import Counter
from dataclasses import dataclass

from utils import extract_ip, is_failed_login


@dataclass(frozen=True)
class DetectionEvent:
    """A parsed failed-login event and the resulting per-IP count."""

    ip: str
    attempts: int
    threshold_reached: bool


class DetectionEngine:
    """Track failed SSH login events independently for one monitor session."""

    def __init__(self, threshold=3):
        if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 1:
            raise ValueError("threshold must be a positive integer")

        self.threshold = threshold
        self.failed_attempts = Counter()
        self._alerted_ips = set()

    def analyze(self, line):
        """Return a DetectionEvent for a supported failure, otherwise None.

        Each IP produces one threshold event per engine session. Counts are
        intentionally cumulative for the process lifetime; there is no
        rolling time window or persistence layer.
        """
        if not is_failed_login(line):
            return None

        ip = extract_ip(line)
        if ip is None:
            return None

        self.failed_attempts[ip] += 1
        attempts = self.failed_attempts[ip]
        threshold_reached = (
            attempts >= self.threshold and ip not in self._alerted_ips
        )
        if threshold_reached:
            self._alerted_ips.add(ip)

        return DetectionEvent(
            ip=ip,
            attempts=attempts,
            threshold_reached=threshold_reached,
        )
