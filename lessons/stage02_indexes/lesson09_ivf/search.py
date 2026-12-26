"""Small, inspectable L2 search. IDs are row numbers.

查询统一校验：二维矩阵、中心形状、查询形状、有限数值和正整数 K。
验证失败直接报错，不能靠广播或切片偶然产生结果。"""

import numpy as np


def check_matrix(x, name="x"):
    x = np.asarray(x)
    if x.ndim != 2 or x.shape[0] == 0 or x.shape[1] == 0:
        raise ValueError(f"{name} 必须是非空二维矩阵")
    x = x.astype(np.float64)
    if not np.isfinite(x).all():
        raise ValueError(f"{name} 含 NaN 或 Inf")
    return x


def check_query(q, dim):
    q = np.asarray(q)
    if q.shape != (dim,):
        raise ValueError(f"查询必须是 {dim} 维向量，得到 {q.shape}")
    q = q.astype(np.float64)
    if not np.isfinite(q).all():
        raise ValueError("查询含 NaN 或 Inf")
    return q


def check_k(k):
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise TypeError("k 必须为整数")
    if k < 1:
        raise ValueError("k 必须为正")
    return int(k)


def distances(x, q):
    return ((x - q) ** 2).sum(axis=1)


def search(x, q, k, candidates=None):
    x = check_matrix(x)
    q = check_query(q, x.shape[1])
    k = check_k(k)
    ids = np.arange(len(x)) if candidates is None else np.asarray(candidates, dtype=int)
    scores = distances(x[ids], q)
    order = np.lexsort((ids, scores))[:k]
    return [(int(ids[i]), float(scores[i])) for i in order]


class IVF:
    def __init__(self, x, centers):
        # Fixed centers for the lesson. Assign each row to its nearest center.
        self.x = check_matrix(x)
        self.centers = check_matrix(centers)
        if self.x.shape[1] != self.centers.shape[1]:
            raise ValueError("中心与数据的维度不一致")
        labels = np.stack([distances(self.x, c) for c in self.centers]).argmin(axis=0)
        self.lists = [np.flatnonzero(labels == i) for i in range(len(self.centers))]

    def query(self, q, k, nprobe):
        if isinstance(nprobe, bool) or not isinstance(nprobe, (int, np.integer)):
            raise TypeError("nprobe 必须为整数")
        if not 1 <= nprobe <= len(self.centers):
            raise ValueError("invalid nprobe")
        q = check_query(q, self.x.shape[1])
        k = check_k(k)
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
