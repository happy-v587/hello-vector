import unittest

import numpy as np

from .ivfpq import IVFPQ


class TestPQ(unittest.TestCase):
    def test_full_rerank(self):
        x = np.random.default_rng(3).random((90, 8), dtype=np.float32)
        index = IVFPQ(x)
        for q in x[:10]:
            gold = np.argsort(((x - q) ** 2).sum(axis=1))[:5].tolist()
            self.assertEqual(index.search(q, 8, 90, 5), gold)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            IVFPQ(np.ones((12, 7)), parts=2)
