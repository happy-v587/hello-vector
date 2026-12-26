import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock


class Service:
    """单写进程，二维向量，字符串主键。"""

    def __init__(self, folder):
        self.log, self.snap = (Path(folder) / f for f in ("wal", "snapshot"))
        self.lock = Lock()
        self.queries = 0
        self.failed = False
        self.seq, self.rows = (
            json.loads(self.snap.read_text()) if self.snap.exists() else (0, {})
        )
        with self.log.open("a+b") as f:
            f.seek(0)
            while True:
                start = f.tell()
                line = f.readline()
                if not line.endswith(b"\n"):
                    f.truncate(start)
                    break
                seq, key, value = json.loads(line)
                if seq <= self.seq:
                    continue
                if seq != self.seq + 1:
                    raise ValueError("日志缺号")
                self._publish(seq, key, value)

    def _publish(self, seq, key, value):
        updated = self.rows.copy()
        if value is None:
            updated.pop(key, None)
        else:
            updated[key] = value
        self.rows, self.seq = updated, seq

    def put(self, key, vector, version="8.0"):
        if not isinstance(key, str) or not isinstance(version, str):
            raise TypeError("主键与版本须为字符串")
        if vector is not None:
            vector = tuple(vector)
            if len(vector) != 2 or not all(map(math.isfinite, vector)):
                raise ValueError("向量无效")
        value = None if vector is None else (vector, version)
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            seq = self.seq + 1
            data = (json.dumps([seq, key, value]) + "\n").encode()
            self.failed = True
            with self.log.open("ab") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            self._publish(seq, key, value)
            self.failed = False
            return seq

    def delete(self, key):
        return self.put(key, None)

    def search(self, q, version="8.0", k=2):
        with self.lock:
            view = self.rows
            self.queries += 1
        return sorted(
            (math.dist(q, v), key) for key, (v, tag) in view.items() if tag == version
        )[:k]

    def checkpoint(self):
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            temp = self.snap.with_suffix(".tmp")
            with temp.open("w") as f:
                json.dump([self.seq, self.rows], f)
                f.flush()
                os.fsync(f.fileno())
            temp.replace(self.snap)
            self.log.write_bytes(b"")


def crash(folder):
    db = Service(folder)
    db.put("A", [1, 0])
    db.put("A", [2, 0])
    db.put("B", [0, 0])
    seq = db.delete("B")
    assert seq == 4
    os._exit(17)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        crash(sys.argv[1])
    with tempfile.TemporaryDirectory() as folder:
        child = subprocess.run([sys.executable, __file__, folder], check=False)
        assert child.returncode == 17
        db = Service(folder)
        assert db.search([0, 0]) == [(2.0, "A")]
        print("异常退出后恢复", db.seq, db.search([0, 0]))
        db.checkpoint()
        with ThreadPoolExecutor(4) as pool:
            jobs = [
                pool.submit(db.put, str(i), [i, 0], "5.7")
                if i % 2
                else pool.submit(db.search, [0, 0])
                for i in range(20)
            ]
            results = [job.result() for job in jobs]
        assert all(x == [(2.0, "A")] for x in results[::2])
        again = Service(folder)
        assert again.seq == 14 and len(again.rows) == 11
        print("查询次数", db.queries, "重启序号", again.seq, "可见行", len(again.rows))
