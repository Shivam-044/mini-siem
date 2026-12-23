import time


def follow(file, poll_interval=0.1):
    """Yield new lines appended to an already-open file.

    The short sleep prevents a busy-wait loop from consuming a CPU core
    while the log file is idle.
    """
    if poll_interval < 0:
        raise ValueError("poll_interval must be non-negative")

    file.seek(0, 2)  # Start at the current end of the log.
    while True:
        line = file.readline()
        if line:
            yield line
        else:
            time.sleep(poll_interval)
