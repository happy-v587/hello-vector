"""单机教学服务：目录排他所有权 + WAL + 落盘段 + 压实 + 快照。

数据流（第 19–24 课的机制都接在这里）：
  写请求 → 校验 → 追加 WAL → fsync → 更新内存增量表（MemTable）
  flush   → 把增量表写成不可变段文件（原子改名 + fsync 目录）→ 截断 WAL
  checkpoint → flush 后写快照序号（快照只记录序号，数据在段里）
  compact → 合并所有段，按主键保留最新版本（含 tombstone 语义）
  恢复    → 读快照序号 → 重放段 → 重放 WAL（旧日志跳过、缺号/冲突报错）

已知边界：单写进程（目录级排他锁强制）；真实断电、介质损坏和目录
同步的硬件语义没有验证，见课程正文。"""

import fcntl
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import RLock


def _fsync_dir(path):
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def _apply(rows, seq, key, value):
    """value 为 None 是删除标记，否则是 [vector, version] 或
    [vector, version, text]（第 16 课的元数据列）。返回新视图。"""
    updated = rows.copy()
    if value is None:
        updated.pop(key, None)
    else:
        text = value[2] if len(value) > 2 else None
        updated[key] = (seq, tuple(value[0]), value[1], text)
    return updated


class Service:
    """单写进程，向量主键为字符串。默认二维（第 24 课教学），
    第 39 课的 RAG 用更高维度的主题/模型向量。"""

    def __init__(self, folder, dimension=2):
        if isinstance(dimension, bool) or not isinstance(dimension, int) or dimension < 1:
            raise ValueError("维度必须为正整数")
        self.dim = dimension
        self.folder = Path(folder)
        self.wal_path = self.folder / "wal"
        self.snap_path = self.folder / "snapshot"
        self.seg_dir = self.folder / "segments"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.seg_dir.mkdir(exist_ok=True)
        # 目录级排他所有权：第二个 writer 必须拒绝打开，而不是各写各的日志。
        self._lock_file = open(self.folder / "LOCK", "a+b")
        try:
            fcntl.flock(self._lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._lock_file.close()
            self._lock_file = None
            raise RuntimeError("目录已被另一个服务打开") from None
        self.lock = RLock()
        self.queries = 0
        self.failed = False
        self.rows = {}  # key -> (seq, vector, version)，段与增量表合并后的可见状态
        self.mem = {}  # key -> (seq, vector, version)，自上次 flush 以来的增量
        self.seq = 0
        self.base = 0  # 段与快照已覆盖的序号
        self._recover()

    def close(self):
        with self.lock:
            if self._lock_file is not None:
                fcntl.flock(self._lock_file, fcntl.LOCK_UN)
                self._lock_file.close()
                self._lock_file = None

    # ---------- 恢复 ----------

    def _recover(self):
        base = 0
        if self.snap_path.exists():
            base = json.loads(self.snap_path.read_text())["seq"]
        rows = {}
        for path in sorted(self.seg_dir.glob("*.seg")):
            with path.open() as f:
                for line in f:
                    if not line.endswith("\n"):
                        raise ValueError("段文件损坏")
                    seq, key, value = json.loads(line)
                    rows = _apply(rows, seq, key, value)
                    base = max(base, seq)
        applied = {}
        pending = {}
        covered = base  # 快照与段已经覆盖的序号
        with self.wal_path.open("a+b") as f:
            f.seek(0)
            while True:
                start = f.tell()
                line = f.readline()
                if not line.endswith(b"\n"):
                    f.truncate(start)  # 末尾半条记录：丢弃，见第 20 课
                    break
                seq, key, value = json.loads(line)
                if seq <= covered:
                    continue  # 快照/段已覆盖的旧日志，幂等跳过
                if seq != base + 1:
                    raise ValueError("日志缺号")
                if seq in applied and applied[seq] != (key, value):
                    raise ValueError("日志冲突：同一序号内容不同")
                applied[seq] = (key, value)
                pending[key] = (seq, value)  # 待刷盘的增量，含删除标记
                rows = _apply(rows, seq, key, value)
                base = seq
        self.rows, self.mem, self.seq, self.base = rows, pending, base, base

    # ---------- 写入路径 ----------

    def _check(self, key, vector, version, text):
        if not isinstance(key, str) or not isinstance(version, str):
            raise TypeError("主键与版本须为字符串")
        if text is not None and not isinstance(text, str):
            raise TypeError("元数据文本须为字符串")
        if vector is not None:
            vector = tuple(vector)
            if len(vector) != self.dim or not all(map(math.isfinite, vector)):
                raise ValueError("向量无效")
        return None if vector is None else (vector, version, text)

    def put(self, key, vector, version="8.0", text=None):
        value = self._check(key, vector, version, text)
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            seq = self.seq + 1
            data = (json.dumps([seq, key, value]) + "\n").encode()
            self.failed = True
            with self.wal_path.open("ab") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            self.rows = _apply(self.rows, seq, key, value)
            self.mem[key] = (seq, value)
            self.seq = seq
            self.failed = False
            return seq

    def delete(self, key):
        return self.put(key, None)

    def flush(self):
        """把增量表写成不可变段。段里每个主键只留最新版本。"""
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            if not self.mem:
                return 0
            entries = [(seq, key, value) for key, (seq, value) in self.mem.items()]
            entries.sort()
            first = entries[0][0]
            last = self.seq
            tmp = self.seg_dir / ".tmp"
            with tmp.open("w") as f:
                for seq, key, value in entries:
                    f.write(json.dumps([seq, key, value]) + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.seg_dir / f"{first:06d}-{last:06d}.seg")
            _fsync_dir(self.seg_dir)
            self.base = last
            self.mem = {}
            with self.wal_path.open("wb") as f:
                f.write(b"")
                f.flush()
                os.fsync(f.fileno())
            return len(entries)

    def compact(self):
        """合并所有段：按主键保留最新版本，删除标记只在本轮覆盖范围内丢弃。"""
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            if self.mem:
                raise RuntimeError("压实前先 flush 增量表")
            segments = sorted(self.seg_dir.glob("*.seg"))
            if len(segments) < 2:
                return 0
            latest = {}
            for path in segments:
                for line in path.read_text().splitlines():
                    seq, key, value = json.loads(line)
                    if key not in latest or seq > latest[key][0]:
                        latest[key] = (seq, value)
            # 本轮合并覆盖全部旧段，最新版本是删除标记的键可以直接丢掉；
            # 只合并一部分段时不能这样做，见第 21 课。
            latest = {k: v for k, v in latest.items() if v[1] is not None}
            tmp = self.seg_dir / ".tmp"
            with tmp.open("w") as f:
                for key, (seq, value) in sorted(latest.items()):
                    f.write(json.dumps([seq, key, value]) + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.seg_dir / f"{self.base:06d}-compact.seg")
            for path in segments:
                path.unlink()
            _fsync_dir(self.seg_dir)
            return len(segments)

    def checkpoint(self):
        with self.lock:
            if self.failed:
                raise RuntimeError("请重新打开服务")
            self.flush()
            tmp = self.snap_path.with_suffix(".tmp")
            with tmp.open("w") as f:
                json.dump({"seq": self.base}, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.snap_path)
            _fsync_dir(self.folder)
            return self.base

    # ---------- 查询路径 ----------

    def search(self, q, version="8.0", k=2):
        # 先统一校验，再读视图：空库也要拒绝坏输入，而不是静默返回空。
        if isinstance(k, bool) or not isinstance(k, int):
            raise TypeError("top_k 必须为整数")
        if k <= 0:
            raise ValueError("top_k 必须为正")
        if not isinstance(version, str):
            raise TypeError("版本过滤必须为字符串")
        vector = tuple(q)
        if len(vector) != self.dim or not all(map(math.isfinite, vector)):
            raise ValueError("向量维度或数值错误")
        with self.lock:
            view = self.rows
            self.queries += 1
        return sorted(
            (math.dist(vector, v), key)
            for key, (_, v, tag, _text) in view.items()
            if tag == version
        )[:k]


def crash(folder):
    db = Service(folder)
    db.put("A", [1, 0])
    db.put("A", [2, 0])
    db.put("B", [0, 0])
    seq = db.delete("B")
    assert seq == 4
    os._exit(17)  # 不运行 close，模拟异常退出


if __name__ == "__main__":
    if len(sys.argv) > 1:
        crash(sys.argv[1])
    with tempfile.TemporaryDirectory() as folder:
        child = subprocess.run([sys.executable, __file__, folder], check=False)
        assert child.returncode == 17
        db = Service(folder)
        assert db.search([0, 0]) == [(2.0, "A")]
        print("异常退出后恢复", db.seq, db.search([0, 0]))
        try:
            Service(folder)
            raise AssertionError("同进程双开应当被拒绝")
        except RuntimeError as error:
            print(error)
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
        db.close()
        again = Service(folder)
        assert again.seq == 14 and len(again.rows) == 11
        print("查询次数", db.queries, "重启序号", again.seq, "可见行", len(again.rows))
        again.flush()
        segments = sorted(p.name for p in again.seg_dir.glob("*.seg"))
        print("压实前段数", len(segments), segments)
        again.compact()
        merged = sorted(p.name for p in again.seg_dir.glob("*.seg"))
        print("压实后段数", len(merged), merged)
        again.close()
        final = Service(folder)
        assert final.rows == again.rows and final.seq == 14
        final.close()
        print("再开服务一致", final.seq, len(final.rows))
