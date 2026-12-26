import tempfile
import unittest

from .service import Service


class TestService(unittest.TestCase):
    def test_partial_and_reappend(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.close()
            with open(db.wal_path, "ab") as f:
                f.write(b'[2,"b"')
            db = Service(tmp)
            db.put("c", [3, 4])
            db.close()
            self.assertEqual(Service(tmp).search([0, 0]), [(0, "a"), (5, "c")])

    def test_duplicate_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [1, 0])
            db.delete("a")
            log = db.wal_path.read_bytes()
            db.checkpoint()
            with db.wal_path.open("wb") as f:
                f.write(log)  # 旧日志再次出现：快照/段已覆盖，幂等跳过
            db.close()
            reopened = Service(tmp)
            self.assertEqual(reopened.search([0, 0]), [])
            reopened.close()

    def test_conflicting_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.close()
            with open(db.wal_path, "ab") as f:
                f.write(b'[1,"a",[[1,1],"8.0"]]\n')  # 同序号不同内容
            with self.assertRaises(ValueError):
                Service(tmp)

    def test_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            Service(tmp).close()
            with open(tmp + "/wal", "wb") as f:
                f.write(b'[2,"b",null]\n')
            with self.assertRaises(ValueError):
                Service(tmp)

    def test_dual_writer_same_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Service(tmp)
            a.put("a", [1, 0])
            with self.assertRaises(RuntimeError):
                Service(tmp)  # 同进程双对象必须拒绝，防止两条序号 1 的日志
            a.close()
            b = Service(tmp)  # 关闭后重开正常
            self.assertEqual(b.search([0, 0]), [(1, "a")])
            b.close()

    def test_checkpoint_then_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.checkpoint()
            db.put("b", [1, 0])
            db.close()
            again = Service(tmp)
            self.assertEqual(again.search([0, 0]), [(0, "a"), (1, "b")])
            again.close()

    def test_flush_and_compact(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.flush()
            db.put("b", [1, 0])
            db.put("a", [5, 0])  # 更新 a：压实后只保留新版本
            db.flush()
            segments = sorted(p.name for p in db.seg_dir.glob("*.seg"))
            self.assertEqual(len(segments), 2)
            db.compact()
            merged = sorted(p.name for p in db.seg_dir.glob("*.seg"))
            self.assertEqual(len(merged), 1)
            db.close()
            again = Service(tmp)
            self.assertEqual(again.search([0, 0]), [(1, "b"), (5, "a")])
            again.close()

    def test_tombstone_compacted(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.flush()
            db.delete("a")  # 删除标记写在第二个段里
            db.flush()
            db.compact()  # 全量合并后删除标记可以丢弃
            db.close()
            again = Service(tmp)
            self.assertEqual(again.search([0, 0]), [])
            again.close()

    def test_invalid_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            for bad in [
                lambda: db.search([0, 0], k=-1),
                lambda: db.search([0, 0], k=0),
                lambda: db.search([0, 0], k=1.5),
                lambda: db.search([0, 0], k="2"),
                lambda: db.search([0, 0, 0]),
                lambda: db.search([float("nan"), 0]),
                lambda: db.search([0, float("inf")]),
                lambda: db.search([0, 0], version=8.0),
            ]:
                with self.assertRaises((ValueError, TypeError)):
                    bad()
            # 合法大 K 返回所有可见结果，而不是报错
            db.put("a", [0, 0])
            self.assertEqual(len(db.search([0, 0], k=100)), 1)
            db.close()
            # 空库同样拒绝坏输入
            empty = Service(tmp)
            empty.close()
            empty = Service(tmp)
            with self.assertRaises(ValueError):
                empty.search([0, 0], k=-1)
            empty.close()

    def test_restart_consistency(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            db.put("b", [3, 0])
            db.checkpoint()
            db.put("c", [4, 0])
            db.close()
            first = Service(tmp)
            self.assertEqual(
                first.search([0, 0], k=10), [(0, "a"), (3, "b"), (4, "c")]
            )
            first.close()
            second = Service(tmp)
            self.assertEqual(
                second.search([0, 0], k=10), [(0, "a"), (3, "b"), (4, "c")]
            )
            second.close()


if __name__ == "__main__":
    unittest.main()
