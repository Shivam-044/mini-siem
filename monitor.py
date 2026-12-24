import time


def follow(file, poll_interval=0.1, start_at_end=True):
    """Yield lines appended to an open text file.

    By default, monitoring starts at the current end of the file, like `tail
    -f`. Set ``start_at_end=False`` to process existing lines first. The
    caller owns the file handle and is responsible for closing it.
    """
    if poll_interval <= 0:
        raise ValueError("poll_interval must be positive")

    if start_at_end:
        file.seek(0, 2)

    while True:
        line = file.readline()
        if line:
            yield line
        else:
            time.sleep(poll_interval)
