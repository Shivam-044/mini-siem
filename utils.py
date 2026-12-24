import ipaddress
import re


_IPV4_PATTERN = re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b")


def extract_ip(line):
    """Return the first valid IPv4 address present in a log line."""
    for match in _IPV4_PATTERN.finditer(line):
        candidate = match.group()
        try:
            return str(ipaddress.IPv4Address(candidate))
        except ipaddress.AddressValueError:
            # A malformed candidate should not hide a later valid address.
            continue
    return None


def is_failed_login(line):
    """Recognize the SSH authentication failures supported by this project."""
    lowered = line.casefold()
    return "failed password" in lowered or "invalid user" in lowered
