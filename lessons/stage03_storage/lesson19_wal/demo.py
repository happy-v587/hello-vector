import os
from tempfile import TemporaryFile

with TemporaryFile() as f:
    for n in (1, 2):
        f.write(f"{n}:insert\n".encode())
        print("追加", n)
    f.flush()
    os.fsync(f.fileno())
    print("同步完成，确认 1 和 2")
