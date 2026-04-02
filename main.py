from monitor import follow
from detector import analyze

def main():
    print("=== Mini SIEM Log Monitor Started ===\n")

    try:
        with open("logs.txt", "r") as logfile:
            loglines = follow(logfile)

            for line in loglines:
                analyze(line)

    except FileNotFoundError:
        print("Log file not found!")

if __name__ == "__main__":
    main()