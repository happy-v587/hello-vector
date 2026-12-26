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
