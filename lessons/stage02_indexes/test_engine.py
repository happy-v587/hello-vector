import unittest

import numpy as np

from .dataset import make
from .engine import VectorDB


class TestEngine(unittest.TestCase):
    def test_flat_matches_lesson7_contract(self):
        db = VectorDB(1)
        db.insert(2, (-1,))
        db.insert(1, (1,))
        self.assertEqual(db.search((0,), 1), [(1, 1)])
        self.assertTrue(db.delete(1))
        self.assertFalse(db.delete(1))
        self.assertEqual(db.search((0,)), [(1, 2)])
        for bad in [(), (1, 2), (float("nan"),)]:
            with self.assertRaises(ValueError):
                db.insert(3, bad)
        with self.assertRaises(KeyError):
            db.insert(2, (0,))
        for bad in [-1, 0, 1.5]:
            with self.assertRaises((ValueError, TypeError)):
                db.search((0,), bad)

    def test_switchable_same_data(self):
        x, q, truth = make()
        db = VectorDB(32)
        for i, v in enumerate(x):
            db.insert(i, tuple(v))
        gold = {i: [int(j) for j in truth[i]] for i in range(len(q))}
        flat = {i: [j for _, j in db.search(tuple(q[i]), 10)] for i in range(len(q))}
        self.assertEqual(flat, gold)  # Flat 是精确答案
        for kind, params, minimum in [
            ("IVF", dict(nprobe=32), 2000),
            ("HNSW", dict(ef_search=128), 1800),
            ("IVFPQ", dict(nprobe=32, shortlist=4096), 2000),
        ]:
            db.create_index(kind, nlist=32, parts=4, words=16)
            hits = [
                len(set(j for _, j in db.search(tuple(q[i]), 10, **params)) & set(gold[i]))
                for i in range(len(q))
            ]
            # IVF/IVF-PQ 全探查 + 全量精排找回全部近邻；HNSW 是近似索引
            self.assertGreaterEqual(sum(hits), minimum, kind)

    def test_rebuild_on_mutation(self):
        x, q, truth = make()
        db = VectorDB(32)
        db.insert(0, tuple(x[0]))
        db.insert(1, tuple(x[1]))
        db.create_index("IVF", nlist=2)
        self.assertEqual(len(db.search(tuple(q[0]), 1, nprobe=2)), 1)
        db.delete(0)
        result = db.search(tuple(q[0]), 10, nprobe=2)
        self.assertEqual([i for _, i in result], [1])
        self.assertAlmostEqual(result[0][0], float(np.linalg.norm(q[0] - x[1])), places=6)
        with self.assertRaises(ValueError):
            db.create_index("NOPE")

    def test_empty_search(self):
        db = VectorDB(2)
        self.assertEqual(db.search((0, 0)), [])
        self.assertEqual(db.batch([(0, 0)]), [[]])


if __name__ == "__main__":
    unittest.main()
