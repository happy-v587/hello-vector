from heapq import nsmallest
from math import dist, isfinite
from time import perf_counter


class VectorDB:
    def __init__(self, dimension):
        if dimension < 1:
            raise ValueError("维度必须为正")
        self.d = dimension
        self.rows = {}

    def check(self, vector):
        v = tuple(vector)
        if len(v) != self.d or not all(map(isfinite, v)):
            raise ValueError("向量维度或数值错误")
        return v

    def insert(self, id, vector):
        if id in self.rows:
            raise KeyError(id)
        self.rows[id] = self.check(vector)

    def delete(self, id):
        return self.rows.pop(id, None) is not None

    def search(self, vector, top_k=10):
        q = self.check(vector)
        if top_k <= 0:
            raise ValueError("top_k 必须为正")
        return nsmallest(top_k, ((dist(q, v), i) for i, v in self.rows.items()))

    def batch(self, queries, top_k=10):
        return [self.search(q, top_k) for q in queries]


if __name__ == "__main__":
    db = VectorDB(2)
    db.insert(101, (0, 0))
    db.insert(205, (2, 0))
    print(db.search((1, 0)))
    db.delete(101)
    print(db.batch([(0, 0), (2, 0)]))
    for i in range(10000):
        db.insert(1000 + i, (i, 1))
    start = perf_counter()
    db.batch([(i, 0) for i in range(10)])
    print("10001 行，10 次查询，共 %.2f ms" % ((perf_counter() - start) * 1000))
