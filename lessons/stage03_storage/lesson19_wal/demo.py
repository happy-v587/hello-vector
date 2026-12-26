"""同一条变更 A=(1,0)，两种确认顺序：先确认后同步存在丢失窗口，
先同步后确认把它关闭（硬件是否兑现同步见正文边界）。"""

import os
from tempfile import TemporaryFile


def append_and_sync(f, record):
    f.write(record.encode())
    f.flush()
    os.fsync(f.fileno())


with TemporaryFile() as f:
    print("旧顺序：追加 1 后先确认，再同步")
    f.write("1: A=(1,0)\n".encode())
    print("确认 1（此时数据只在页缓存，进程退出就丢）")
    f.flush()
    os.fsync(f.fileno())
    print("同步完成（确认与同步之间是丢失窗口）")

with TemporaryFile() as f:
    print("WAL 顺序：追加 2 后先同步，再确认")
    f.write("2: A=(1,0)\n".encode())
    f.flush()
    os.fsync(f.fileno())
    print("同步完成，确认 2（窗口关闭）")
