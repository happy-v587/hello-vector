import sys
from math import log2
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lessons.stage05_applications.lesson39_rag.rag import CASES, DOCS, answer, rank


def metrics(order, gold, k=2):
    top = order[:k]
    if len(set(top)) != len(top) or k <= 0 or not gold:
        raise ValueError("需去重排名、正 K 和非空证据集")
    ranks = [r for r, key in enumerate(top, 1) if key in gold]
    gain = sum(1 / log2(1 + r) for r in ranks)
    ideal = sum(1 / log2(2 + i) for i in range(min(k, len(gold))))
    return (
        len(ranks) / k,
        len(ranks) / len(gold),
        1 / ranks[0] if ranks else 0,
        gain / ideal,
    )


if __name__ == "__main__":
    for order in ["AB", "BA"]:
        print(order, "P/R/RR/NDCG", *[round(v, 3) for v in metrics(order, {"B"})])
    labels = [True, False]
    print("教学断言忠实度", sum(labels) / len(labels))
    public = {k: t for k, (s, t) in DOCS.items() if s == "public"}
    for mode in ("原词", "混合与主题筛选"):
        scores = []
        for q, key in zip(CASES[:3], "BAC"):
            order = (
                sorted(public, key=lambda k: -len(set(q) & set(public[k])))
                if mode == "原词"
                else rank(q)[-1]
            )
            print(mode, q, order)
            scores.append(metrics(order, {key})[2])
        print("MRR@2", round(sum(scores) / len(scores), 3))
    start = perf_counter()
    results = [answer(q) for q in CASES]
    print("五问端到端 ms", round((perf_counter() - start) * 1000, 3))
    print("后两问拒答数", results[3:].count("证据不足"))
