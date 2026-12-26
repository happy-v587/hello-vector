import unittest

from ..lesson37_hybrid.fusion import fuse
from ..lesson39_rag.rag import CASES, answer, rank
from .evaluate import metrics


class TestPipeline(unittest.TestCase):
    def test_access(self):
        for q in CASES:
            for ranking in rank(q):
                self.assertNotIn("D", ranking)
        for q in CASES[3:]:
            self.assertEqual(answer(q), "证据不足")

    def test_citations(self):
        for q, key in zip(CASES[:3], "BAC"):
            self.assertTrue(answer(q).endswith(f"[{key}]"))

    def test_duplicate(self):
        self.assertEqual(fuse("AAB", "CB"), fuse("AB", "CB"))

    def test_metrics(self):
        self.assertEqual(metrics("AB", {"B"})[:3], (0.5, 1, 0.5))
        self.assertEqual(metrics("AC", {"B"}), (0, 0, 0, 0))
