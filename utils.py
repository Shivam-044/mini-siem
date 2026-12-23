import ipaddress
import re


_IPV4_PATTERN = re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b")


def extract_ip(line):
    """Extract and validate the first IPv4 address found in a log line."""
    match = _IPV4_PATTERN.search(line)
    if not match:
        return None

    try:
        return str(ipaddress.IPv4Address(match.group()))
    except ipaddress.AddressValueError:
        return None
