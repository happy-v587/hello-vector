import unittest

from .model_experiments import parse_verdict

PROMPT = '判断资料能否回答问题，只回答"相关"或"不相关"。问题：x 资料：y'


class TestModelParsing(unittest.TestCase):
    def test_positive(self):
        raw = f"{PROMPT}相关\nExiting..."
        self.assertEqual(parse_verdict(raw, PROMPT), 1)

    def test_negative(self):
        raw = f"{PROMPT}不相关\nExiting..."
        self.assertEqual(parse_verdict(raw, PROMPT), 0)

    def test_both_words_means_negative(self):
        raw = f"{PROMPT}相关和不相关\nExiting..."
        self.assertEqual(parse_verdict(raw, PROMPT), 0)

    def test_garbage_means_negative(self):
        raw = f"{PROMPT}无法回答\nExiting..."
        self.assertEqual(parse_verdict(raw, PROMPT), 0)

    def test_empty_output(self):
        self.assertEqual(parse_verdict("", PROMPT), 0)


if __name__ == "__main__":
    unittest.main()
