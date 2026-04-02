def follow(file):
    file.seek(0, 2)  # move to end
    while True:
        line = file.readline()
        if not line:
            continue
        yield line