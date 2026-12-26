"""阶段二综合引擎：统一 ID、距离、Top-K、批量与构建 API。

同一批数据与查询可以在 Flat / IVF / HNSW / IVF-PQ 之间切换，区别
只来自算法与参数。精确答案始终由 Flat 路径给出。输入契约沿用
第 7 课：维度与有限性校验、重复 ID 拒绝、删除返回是否成功、
search 返回 (距离, ID) 列表。索引构建后再插入/删除会按当前参数
重建索引，教学数据量下成本可忽略。[教学实现]"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "lesson11_hnsw"))
from hnsw import Graph  # noqa: E402


def _validate_vector(vector, dim):
    v = tuple(vector)
    if len(v) != dim or not all(map(math.isfinite, v)):
        raise ValueError("向量维度或数值错误")
    return v


def _validate_k(k):
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("top_k 必须为整数")
    if k < 1:
        raise ValueError("top_k 必须为正")
    return k


class _IVF:
    """通用 IVF：按最近中心分桶，候选按原向量算精确距离。"""

    def __init__(self, rows, dim, nlist=32, seed=0):
        self.rows, self.dim = rows, dim
        ids = sorted(rows)
        x = np.array([rows[i] for i in ids], dtype=np.float64)
        rng = np.random.default_rng(seed)
        self.centers = self._train(x, nlist, rng)
        labels = ((x[:, None, :] - self.centers[None, :, :]) ** 2).sum(axis=2).argmin(1)
        self.buckets = {
            i: [ids[j] for j in np.flatnonzero(labels == i)] for i in range(nlist)
        }

    @staticmethod
    def _train(x, k, rng):
        if k > len(x):
            k = len(x)
        centers = x[rng.choice(len(x), k, replace=False)].copy()
        for _ in range(15):
            labels = ((x[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2).argmin(1)
            updated = centers.copy()
            for j in range(k):
                group = x[labels == j]
                if len(group):
                    updated[j] = group.mean(axis=0)
            if np.array_equal(centers, updated):
                break
            centers = updated
        return centers

    def search(self, q, k, nprobe=8):
        q = _validate_vector(q, self.dim)
        k = _validate_k(k)
        if nprobe < 1:
            raise ValueError("invalid nprobe")
        order = ((self.centers - q) ** 2).sum(axis=1).argsort()
        candidates = [
            i for j in order[: min(nprobe, len(self.centers))] for i in self.buckets[int(j)]
        ]
        return sorted(
            (math.dist(q, self.rows[i]), i) for i in candidates
        )[:k]


class _HNSW:
    """第 11 课的多层导航图，ID 与坐标分离。"""

    def __init__(self, rows, dim, M=16, ef_construction=64, seed=0):
        self.rows, self.dim = rows, dim
        self.graph = Graph(m=M, build=ef_construction, seed=seed)
        for i in sorted(rows):
            self.graph.insert(i, rows[i])

    def search(self, q, k, ef_search=16):
        q = _validate_vector(q, self.dim)
        k = _validate_k(k)
        return self.graph.search(q, max(ef_search, k))[:k]


class _IVFPQ:
    """IVF + 残差 PQ：桶内按 ADC 距离取短名单，再用原向量精排。"""

    def __init__(self, rows, dim, nlist=32, parts=4, words=16, seed=0):
        self.rows, self.dim = rows, dim
        ids = sorted(rows)
        x = np.array([rows[i] for i in ids], dtype=np.float64)
        rng = np.random.default_rng(seed)
        self.centers = _IVF._train(x, nlist, rng)
        labels = ((x[:, None, :] - self.centers[None, :, :]) ** 2).sum(axis=2).argmin(1)
        self.buckets = {
            i: [ids[j] for j in np.flatnonzero(labels == i)] for i in range(nlist)
        }
        residual = x - self.centers[labels]
        self.books = [
            _IVF._train(block, words, rng) for block in np.split(residual, parts, axis=1)
        ]
        self.codes = {}
        blocks = np.split(residual, parts, axis=1)
        for m, (block, book) in enumerate(zip(blocks, self.books)):
            cell = ((block[:, None, :] - book[None, :, :]) ** 2).sum(axis=2).argmin(1)
            for i, code in zip(ids, cell):
                self.codes.setdefault(i, {})[m] = int(code)
        self.parts = parts

    def search(self, q, k, nprobe=8, shortlist=40):
        q = _validate_vector(q, self.dim)
        k = _validate_k(k)
        if nprobe < 1:
            raise ValueError("invalid nprobe")
        order = ((self.centers - q) ** 2).sum(axis=1).argsort()
        scored = []
        for j in order[: min(nprobe, len(self.centers))]:
            center = self.centers[int(j)]
            tables = [
                ((book - block) ** 2).sum(axis=1)
                for block, book in zip(np.split(q - center, self.parts), self.books)
            ]
            for i in self.buckets[int(j)]:
                adc = sum(tables[m][code] for m, code in self.codes[i].items())
                scored.append((adc, i))
        ids = [i for _, i in sorted(scored)[:shortlist]]
        return sorted((math.dist(q, self.rows[i]), i) for i in ids)[:k]


class VectorDB:
    def __init__(self, dimension):
        if (
            isinstance(dimension, bool)
            or not isinstance(dimension, int)
            or dimension < 1
        ):
            raise ValueError("维度必须为正整数")
        self.d = dimension
        self.rows = {}
        self.index = None
        self.index_type = "Flat"
        self.index_params = {}

    def insert(self, id, vector):
        if id in self.rows:
            raise KeyError(id)
        v = _validate_vector(vector, self.d)
        self.rows[id] = v
        self._rebuild()
        return id

    def delete(self, id):
        if id not in self.rows:
            return False
        del self.rows[id]
        self._rebuild()
        return True

    def _rebuild(self):
        if self.index_type != "Flat":
            known = {
                "IVF": {"nlist", "seed"},
                "HNSW": {"M", "ef_construction", "seed"},
                "IVFPQ": {"nlist", "parts", "words", "seed"},
            }
            params = {k: v for k, v in self.index_params.items() if k in known[self.index_type]}
            self.index = {
                "IVF": _IVF,
                "HNSW": _HNSW,
                "IVFPQ": _IVFPQ,
            }[self.index_type](self.rows, self.d, **params)

    def create_index(self, index_type="Flat", **params):
        builders = {"Flat", "IVF", "HNSW", "IVFPQ"}
        if index_type not in builders:
            raise ValueError(f"未知索引类型 {index_type}")
        self.index_type = index_type
        self.index_params = dict(params)
        self.index = None
        self._rebuild()

    def search(self, vector, top_k=10, **params):
        q = _validate_vector(vector, self.d)
        top_k = _validate_k(top_k)
        if not self.rows:
            return []
        if self.index is None:
            from heapq import nsmallest

            return nsmallest(top_k, ((math.dist(q, v), i) for i, v in self.rows.items()))
        return self.index.search(q, top_k, **params)

    def batch(self, queries, top_k=10, **params):
        return [self.search(q, top_k, **params) for q in queries]


if __name__ == "__main__":
    db = VectorDB(2)
    db.insert(101, (0, 0))
    db.insert(205, (2, 0))
    print("Flat", db.search((1, 0)))
    db.create_index("IVF", nlist=2)
    print("IVF", db.search((1, 0), nprobe=2))
