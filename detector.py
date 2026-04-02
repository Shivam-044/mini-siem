from utils import extract_ip

failed_attempts = {}

THRESHOLD = 3  # attempts before alert

def analyze(line):
    if "Failed password" in line or "Invalid user" in line:
        ip = extract_ip(line)

        if ip:
            failed_attempts[ip] = failed_attempts.get(ip, 0) + 1

            print(f"[!] Failed login from {ip} (Attempts: {failed_attempts[ip]})")

            if failed_attempts[ip] >= THRESHOLD:
                alert(ip)

def alert(ip):
    print(f"\n🚨 ALERT: Suspicious activity detected from {ip} 🚨\n")