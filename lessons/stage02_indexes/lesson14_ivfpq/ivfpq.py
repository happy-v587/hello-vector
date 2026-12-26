"""教学版 IVF-PQ。按子空间训练残差码本，保留原向量用于精排。"""

import numpy as np


def squared(x, centers):
    return ((x[:, None] - centers[None, :]) ** 2).sum(axis=2)


def train(x, k, rng):
    centers = x[rng.choice(len(x), k, replace=False)].copy()
    for _ in range(15):
        labels = squared(x, centers).argmin(axis=1)
        updated = centers.copy()
        for j in range(k):
            group = x[labels == j]
            if len(group):
                updated[j] = group.mean(axis=0)
        if np.array_equal(centers, updated):
            break
        centers = updated
    return centers


class IVFPQ:
    def __init__(self, x, lists=8, parts=4, words=16):
        self.x = np.asarray(x, dtype=np.float32).copy()
        if not 1 <= words <= 256 or parts < 1 or self.x.shape[1] % parts:
            raise ValueError("子空间应等宽，码本最多 256 项")
        rng = np.random.default_rng(17)
        self.centers = train(self.x, lists, rng)
        labels = squared(self.x, self.centers).argmin(axis=1)
        self.buckets = [np.flatnonzero(labels == j) for j in range(lists)]
        residual = self.x - self.centers[labels]
        blocks = np.split(residual, parts, axis=1)
        self.books = [train(block, words, rng) for block in blocks]
        # 为便于观察，每个编号占一字节，不做位打包。
        self.codes = np.column_stack(
            [
                squared(block, book).argmin(axis=1)
                for block, book in zip(blocks, self.books)
            ]
        ).astype(np.uint8)

    def search(self, q, probes, shortlist, k):
        if not 1 <= probes <= len(self.centers) or not 1 <= k <= shortlist:
            raise ValueError("检查探查数和候选数")
        q = np.asarray(q, dtype=np.float32)
        if q.shape != self.x.shape[1:]:
            raise ValueError("维度不一致")
        order = np.argsort(squared(q[None, :], self.centers)[0])
        candidates = []
        for j in order[:probes]:
            ids = self.buckets[j]
            scores = np.zeros(len(ids))
            blocks = np.split(q - self.centers[j], len(self.books))
            for m, (block, book) in enumerate(zip(blocks, self.books)):
                table = ((book - block) ** 2).sum(axis=1)
                scores += table[self.codes[ids, m]]
            candidates.extend(zip(scores, ids))
        ids = [int(i) for _, i in sorted(candidates)[:shortlist]]
        return sorted(ids, key=lambda i: (((self.x[i] - q) ** 2).sum(), i))[:k]


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    x = rng.random((512, 16), dtype=np.float32)
    queries = rng.random((20, 16), dtype=np.float32)
    db = IVFPQ(x)
    truth = np.argsort(squared(queries, x), axis=1)[:, :5]
    for probes, shortlist in [(1, 5), (8, 5), (8, 40), (8, 512)]:
        hits = [
            len(set(db.search(q, probes, shortlist, 5)) & set(gold))
            for q, gold in zip(queries, truth)
        ]
        print("查桶", probes, "精排数", shortlist, "平均 Recall@5", sum(hits) / 100)
