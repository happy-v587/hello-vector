import unittest

from .bm25 import bm25


class TestBM25(unittest.TestCase):
    def test_normal_corpus(self):
        docs = [s.split() for s in ["复制 错误 E42", "复制 错误 E55", "归档 备份"]]
        scores = bm25(["E42"], docs)
        self.assertEqual(len(scores), 3)
        self.assertGreater(scores[0], 0)
        self.assertEqual(scores[1], 0)

    def test_empty_corpus(self):
        self.assertEqual(bm25(["E42"], []), [])
        self.assertEqual(bm25([], ["a", "b"]), [0.0, 0.0])

    def test_all_empty_docs(self):
        self.assertEqual(bm25(["E42"], ["", ""]), [0.0, 0.0])

    def test_partial_empty_docs(self):
        docs = ["", "复制 错误 E42"]
        scores = bm25(["E42"], docs)
        self.assertGreater(scores[1], 0)
        self.assertEqual(scores[0], 0)

    def test_missing_word(self):
        docs = ["a b", "c d"]
        self.assertEqual(bm25(["zz"], docs), [0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
