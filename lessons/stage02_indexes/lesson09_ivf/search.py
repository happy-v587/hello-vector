"""Small, inspectable L2 search. IDs are row numbers."""

import numpy as np


def distances(x, q):
    return ((x - q) ** 2).sum(axis=1)


def search(x, q, k, candidates=None):
    if k < 1:
        raise ValueError("k must be positive")
    ids = np.arange(len(x)) if candidates is None else np.asarray(candidates, dtype=int)
    scores = distances(x[ids], q)
    order = np.lexsort((ids, scores))[:k]
    return [(int(ids[i]), float(scores[i])) for i in order]


class IVF:
    def __init__(self, x, centers):
        # Fixed centers for the lesson. Assign each row to its nearest center.
        self.x = np.array(x, dtype=np.float32)
        self.centers = np.array(centers, dtype=np.float32)
        labels = np.stack([distances(self.x, c) for c in self.centers]).argmin(axis=0)
        self.lists = [np.flatnonzero(labels == i) for i in range(len(self.centers))]

    def query(self, q, k, nprobe):
        if not 1 <= nprobe <= len(self.centers):
            raise ValueError("invalid nprobe")
        probes = search(self.centers, q, nprobe)
        ids = np.concatenate([self.lists[i] for i, _ in probes])
        return search(self.x, q, k, ids), len(ids)


if __name__ == "__main__":
    x = np.array([[0, 0], [1, 0], [4, 0], [5.1, 0], [9, 0], [10, 0]], dtype=np.float32)
    q = np.array([4.9, 0], dtype=np.float32)
    index = IVF(x, [[2, 0], [8, 0]])
    truth = search(x, q, 2)
    print("Flat", [(i, round(d, 3)) for i, d in truth])
    for p in (1, 2):
        result, count = index.query(q, 2, p)
        recall = len(dict(result).keys() & dict(truth).keys()) / len(truth)
        print(
            f"nprobe={p}  IDs={[i for i, _ in result]}  "
            f"距离计算={len(index.centers)}+{count}  Recall@2={recall:.0%}"
        )
