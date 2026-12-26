import unittest

from .flat import VectorDB


class TestFlat(unittest.TestCase):
    def test_ties_and_batch(self):
        db = VectorDB(1)
        db.insert(2, [-1])
        db.insert(1, [1])
        self.assertEqual(db.batch([[0]], 1), [[(1, 1)]])
        self.assertTrue(db.delete(1))
        self.assertFalse(db.delete(1))
        self.assertEqual(db.search([0]), [(1, 2)])

    def test_invalid(self):
        db = VectorDB(1)
        for v in [[], [1, 2], [float("nan")]]:
            with self.assertRaises(ValueError):
                db.insert(0, v)
        self.assertEqual(db.search([0]), [])
