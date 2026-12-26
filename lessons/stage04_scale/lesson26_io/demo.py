import mmap
import tempfile

with tempfile.TemporaryFile() as f:
    page = mmap.PAGESIZE
    f.write(b"x" * (64 * page))
    f.flush()
    with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for stride in [1, page]:
            offsets = [stride * i for i in range(64)]
            assert sum(data[i] for i in offsets) == 64 * ord("x")
            print("步长", stride, "逻辑页", len({i // page for i in offsets}))
