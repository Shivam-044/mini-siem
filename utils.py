import ipaddress
import re


_IPV4_PATTERN = re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b")


def extract_ip(line):
    """Extract and validate the first valid IPv4 address found in a log line."""
    for match in _IPV4_PATTERN.finditer(line):
        candidate = match.group()
        try:
            return str(ipaddress.IPv4Address(candidate))
        except ipaddress.AddressValueError:
            # Keep searching: a malformed candidate can precede a valid IP.
            continue

    return None
