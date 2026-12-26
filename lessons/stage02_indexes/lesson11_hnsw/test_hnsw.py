import unittest

from .hnsw import Graph


class TestHNSW(unittest.TestCase):
    def test_duplicate_id_rejected(self):
        g = Graph()
        g.insert(7, (1, 2))
        with self.assertRaises(KeyError):
            g.insert(7, (3, 4))
        # 拒绝后图与坐标不变
        self.assertEqual(len(g.coords), 1)
        self.assertEqual(g.coords[7], (1, 2))

    def test_same_vector_two_ids(self):
        g = Graph(seed=1)
        g.insert(1, (0, 0))
        g.insert(2, (0, 0))  # 向量相同、ID 不同是两个节点
        self.assertEqual(sorted(g.coords), [1, 2])
        results = g.search((0, 0), 4)
        self.assertEqual({i for _, i in results}, {1, 2})
        self.assertTrue(all(d == 0 for d, _ in results))

    def test_empty_graph(self):
        g = Graph()
        self.assertEqual(g.search((1,), 4), [])
        g.insert(9, (0,))
        self.assertEqual([i for _, i in g.search((2,), 1)], [9])

    def test_invalid_width(self):
        g = Graph()
        g.insert(9, (0,))
        with self.assertRaises(ValueError):
            g.search((2,), 0)
        with self.assertRaises(ValueError):
            g.beam(g.layers[0], (2,), 9, 0)

    def test_search_returns_id_and_distance(self):
        g = Graph(seed=3)
        for i, x in enumerate([0, 10, 50]):
            g.insert(100 + i, (x,))
        best = g.search((1,), 1)
        self.assertEqual(best[0][1], 100)
        self.assertAlmostEqual(best[0][0], 1)


if __name__ == "__main__":
    unittest.main()
