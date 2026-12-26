"""阶段二阶段项目：同一批数据与查询在四种索引之间切换。

精确答案由 Flat 给出；其余索引只改变算法与参数。输出为每类
索引的 Recall@10 与单次查询平均耗时，用于观察“省了多少计算，
漏掉多少近邻”。[教学实现，非生产基准]"""

import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dataset import load  # noqa: E402
from engine import VectorDB  # noqa: E402


def recall_at_10(found, gold):
    return len(set(found) & set(gold)) / 10


if __name__ == "__main__":
    x, q, truth = load()
    db = VectorDB(32)
    for i, v in enumerate(x):
        db.insert(i, tuple(v))

    def measure(search):
        start = perf_counter()
        hits = [search(qv, 10) for qv in q]
        elapsed = perf_counter() - start
        mean = sum(
            recall_at_10([i for _, i in row], gold) for row, gold in zip(hits, truth)
        ) / len(truth)
        return mean, elapsed / len(q) * 1000

    flat = measure(lambda v, k: db.search(v, k))
    print("Flat Recall@10 %.3f 平均 ms %.4f" % flat)
    for name, params in [
        ("IVF nprobe=1", dict(nprobe=1)),
        ("IVF nprobe=8", dict(nprobe=8)),
        ("IVF nprobe=32", dict(nprobe=32)),
    ]:
        db.create_index("IVF", nlist=32)
        mean, ms = measure(lambda v, k, p=params: db.search(v, k, **p))
        print(f"{name} Recall@10 {mean:.3f} 平均 ms {ms:.4f}")
    for name, params in [
        ("HNSW efSearch=16", dict(ef_search=16)),
        ("HNSW efSearch=64", dict(ef_search=64)),
        ("HNSW efSearch=128", dict(ef_search=128)),
    ]:
        db.create_index("HNSW", M=16, ef_construction=64)
        mean, ms = measure(lambda v, k, p=params: db.search(v, k, **p))
        print(f"{name} Recall@10 {mean:.3f} 平均 ms {ms:.4f}")
    for name, params in [
        ("IVF-PQ nprobe=1", dict(nprobe=1, shortlist=40)),
        ("IVF-PQ nprobe=8", dict(nprobe=8, shortlist=40)),
        ("IVF-PQ nprobe=8 短名单512", dict(nprobe=8, shortlist=512)),
    ]:
        db.create_index("IVFPQ", nlist=32, parts=4, words=16)
        mean, ms = measure(lambda v, k, p=params: db.search(v, k, **p))
        print(f"{name} Recall@10 {mean:.3f} 平均 ms {ms:.4f}")
