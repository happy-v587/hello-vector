import unittest

from ..lesson37_hybrid.fusion import fuse
from ..lesson39_rag.rag import CASES, KnowledgeBase
from .evaluate import TESTSETS, faithfulness, metrics, mrr, variants


class TestPipeline(unittest.TestCase):
    def setUp(self):
        import tempfile

        self.tmp = tempfile.TemporaryDirectory()
        self.folder = self.tmp.name
        KnowledgeBase.import_manual(self.folder)
        self.kb = KnowledgeBase(self.folder)

    def tearDown(self):
        self.kb.close()
        self.tmp.cleanup()

    def test_access(self):
        for q in CASES:
            for ranking in variants(self.kb, q).values():
                self.assertFalse(any(k.startswith("D:") for k in ranking))
        for q in CASES[3:]:
            self.assertEqual(self.kb.answer(q), "证据不足")

    def test_citations(self):
        for q, key in zip(CASES[:3], "BAC"):
            answer = self.kb.answer(q)
            self.assertTrue(f"[{key}:" in answer, (q, answer))

    def test_duplicate(self):
        self.assertEqual(fuse("AAB", "CB"), fuse("AB", "CB"))

    def test_metrics(self):
        self.assertEqual(metrics("AB", {"B"})[:3], (0.5, 1, 0.5))
        self.assertEqual(metrics("AC", {"B"}), (0, 0, 0, 0))

    def test_variants_ablation(self):
        names = list(variants(self.kb, TESTSETS["训练"][0][0]))
        self.assertEqual(names, ["原词字符重合", "+查询扩展", "+双路融合", "+主题筛选"])
        for name in names:
            for q, g in TESTSETS["开发"]:
                self.assertIsInstance(mrr(variants(self.kb, q)[name], g), float)

    def test_faithfulness_of_actual_answers(self):
        for q, g in [*TESTSETS["训练"], *TESTSETS["测试"]]:
            stats = faithfulness(self.kb, q, g)
            self.assertEqual(stats["supported"], stats["total"], (q, stats))
            self.assertEqual(stats["wrong_cite"], 0, (q, stats))


if __name__ == "__main__":
    unittest.main()
