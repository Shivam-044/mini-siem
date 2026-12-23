from utils import extract_ip

failed_attempts = {}

THRESHOLD = 3  # Failed attempts required before an alert.


def analyze(line):
    """Count failed-login events and alert once when an IP reaches threshold."""
    if "Failed password" not in line and "Invalid user" not in line:
        return

    ip = extract_ip(line)
    if not ip:
        return

    failed_attempts[ip] = failed_attempts.get(ip, 0) + 1
    attempts = failed_attempts[ip]

    print(f"[!] Failed login from {ip} (Attempts: {attempts})")

    # Avoid printing the same threshold alert for every later failed attempt.
    if attempts == THRESHOLD:
        alert(ip)


def alert(ip):
    print(f"\n🚨 ALERT: Suspicious activity detected from {ip} 🚨\n")
