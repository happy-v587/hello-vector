import unittest

import numpy as np

from .search import IVF, search


class SearchTest(unittest.TestCase):
    def test_ties_and_large_k(self):
        self.assertEqual(search(np.array([[1], [-1]]), [0], 3), [(0, 1), (1, 1)])

    def test_boundary(self):
        idx = IVF([[1], [4], [5.1]], [[2], [8]])
        self.assertEqual(idx.query([4.9], 1, 1)[0][0][0], 1)
        self.assertEqual(idx.query([4.9], 1, 2)[0][0][0], 2)

    def test_empty_bucket(self):
        self.assertEqual(IVF([[0]], [[0], [8]]).query([8], 1, 1), ([], 0))

    def test_all_buckets(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(100, 8)).astype("f")
        idx = IVF(x, x[:5])
        for q in rng.normal(size=(20, 8)).astype("f"):
            self.assertEqual(idx.query(q, 10, 5), (search(x, q, 10), 100))

    def test_invalid_probe(self):
        with self.assertRaises(ValueError):
            IVF([[0]], [[0]]).query([0], 1, 0)

    def test_wrong_query_shape(self):
        idx = IVF([[1, 0], [0, 1]], [[0, 0]])
        with self.assertRaises(ValueError):
            idx.query([0], 1, 1)  # 一维查询不能广播成二维
        with self.assertRaises(ValueError):
            idx.query([0, 0, 0], 1, 1)

    def test_nan_rejected(self):
        idx = IVF([[1, 0], [0, 1]], [[0, 0]])
        for bad in ([float("nan"), 0], [0, float("inf")]):
            with self.assertRaises(ValueError):
                idx.query(bad, 1, 1)
            with self.assertRaises(ValueError):
                search(np.array([[1, 0]]), bad, 1)
        with self.assertRaises(ValueError):
            IVF([[float("nan"), 0]], [[0, 0]])

    def test_bad_k(self):
        idx = IVF([[1, 0]], [[0, 0]])
        for bad in (0, -1, 1.5, "2"):
            with self.assertRaises((ValueError, TypeError)):
                idx.query([1, 0], bad, 1)

    def test_bad_matrix(self):
        with self.assertRaises(ValueError):
            search(np.array([1, 0]), [1, 0], 1)  # 一维数据不是矩阵
        with self.assertRaises(ValueError):
            IVF(np.ones((4, 2)), [[0]])  # 中心维度不一致
