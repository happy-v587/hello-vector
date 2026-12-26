"""分层评测：检索命中、排名质量、答案忠实度、消融归因。

- 三套独立问题：训练集调规则、开发集报消融、测试集只测一次；
- 消融：逐个开关查询扩展、向量召回、BM25、主题筛选，定位每一步；
- 忠实度：把实际答案拆成断言，逐条核对是否出自引用的证据；
- 错误分类：错误拒答（有证据却拒答）、错误作答（引用错证据）、
  引用错误（断言不在引用原文里）。固定演示标签不等于系统分数。"""

import sys
from math import log2
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lessons.stage05_applications.lesson39_rag.rag import CASES, KnowledgeBase

TESTSETS = {
    "训练": [
        ("主库宕机后怎么恢复服务？", "B"),
        ("如何恢复误删的表？", "A"),
        ("归档备份看哪里？", "C"),
    ],
    "开发": [
        ("主库故障转移后怎么切？", "B"),
        ("误删表后怎么找回？", "A"),
        ("每日备份在哪看？", "C"),
    ],
    "测试": [
        ("怎么把主库切到从库？", "B"),
        ("表被误删要怎么办？", "A"),
        ("归档记录存哪里？", "C"),
    ],
}
REFUSALS = ["演练排班", "天气如何？"]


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


def char_overlap_order(q, docs):
    return sorted(docs, key=lambda k: -len(set(q) & set(docs[k])))


def variants(kb, q):
    """四种配置的最终排序，各自独立可复现。"""
    from lessons.stage05_applications.lesson39_rag.rag import encode, rerank

    docs = kb.pages()
    query = q.replace("宕机", "宕机 故障转移")
    dense_scores = {
        k: sum(a * b for a, b in zip(encode(query), encode(t))) for k, t in docs.items()
    }
    from lessons.stage05_applications.lesson36_bm25.bm25 import bm25
    from lessons.stage05_applications.lesson37_hybrid.fusion import fuse

    sparse_scores = dict(zip(docs, bm25(query, list(docs.values()))))
    ordered = lambda scores: sorted(scores, key=scores.get, reverse=True)
    dense, sparse = ordered(dense_scores), ordered(sparse_scores)
    fused = fuse(dense, sparse)
    filtered = [k for k in fused if sum(a * b for a, b in zip(encode(q), encode(docs[k])))]
    return {
        "原词字符重合": char_overlap_order(q, docs),
        "+查询扩展": char_overlap_order(query, docs),
        "+双路融合": fused,
        "+主题筛选": rerank(q, filtered, docs),
    }


def mrr(order, gold, k=2):
    for r, key in enumerate(order[:k], 1):
        if key.startswith(gold):
            return 1 / r
    return 0


def faithfulness(kb, q, gold):
    """把实际答案拆成断言，逐条核对引用支持，并分类错误。"""
    answer = kb.answer(q)
    if answer == "证据不足":
        return {"wrong_refuse": 1, "supported": 0, "total": 0, "wrong_cite": 0}
    cited = answer[answer.rfind("[") + 1 : -1]
    text = kb.pages().get(cited, "")
    body = answer[: answer.rfind(" [")]
    claims = [s for s in body.replace("。", "。\n").splitlines() if s]
    supported = sum(1 for claim in claims if claim.strip("。") in text)
    wrong_cite = 0 if cited.startswith(gold) else 1
    return {
        "wrong_refuse": 0,
        "supported": supported,
        "total": len(claims),
        "wrong_cite": wrong_cite,
    }


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        KnowledgeBase.import_manual(folder)
        kb = KnowledgeBase(folder)
        # 手算例子：NDCG 的 0.631 来自正文逐项展开（DCG/IDCG 见 lesson.md）
        for order in ["AB", "BA"]:
            p, r, rr, ndcg = metrics(order, {"B"})
            gains = [1 / log2(1 + i) for i, k in enumerate(order, 1) if k in {"B"}]
            ideal = [1 / log2(2)]  # 只有一个相关证据可排，理想首位收益 1/log2(2)
            print(
                order,
                "P/R/RR/NDCG",
                round(p, 3),
                round(r, 3),
                round(rr, 3),
                f"{ndcg:.3f}",
                "DCG",
                f"{sum(gains):.3f}",
                "IDCG",
                f"{sum(ideal):.3f}",
            )
        # 消融：每个配置在训练/开发/测试集上的 MRR@2
        names = list(variants(kb, TESTSETS["训练"][0][0]))
        print("配置 训练MRR@2 开发MRR@2 测试MRR@2")
        for name in names:
            scores = [
                round(
                    sum(mrr(variants(kb, q)[name], g) for q, g in questions)
                    / len(questions),
                    3,
                )
                for _, questions in TESTSETS.items()
            ]
            print(name, *scores)
        # 开发集逐问：每个配置把正确证据排在第几位（- 表示没进前二）
        print("开发集逐问（正确证据的名次）")
        for q, g in TESTSETS["开发"]:
            row = []
            for name in names:
                order = variants(kb, q)[name]
                hit = next((r for r, k in enumerate(order[:2], 1) if k.startswith(g)), None)
                row.append(str(hit) if hit else "-")
            print(q, *row)
        # 忠实度与错误分类：对训练与测试集的实际回答
        stats = {"supported": 0, "total": 0, "wrong_refuse": 0, "wrong_cite": 0}
        for q, g in [*TESTSETS["训练"], *TESTSETS["测试"]]:
            for key, value in faithfulness(kb, q, g).items():
                stats[key] += value
        print(
            "实际答案忠实度",
            stats["supported"],
            "/",
            stats["total"],
            "错误拒答",
            stats["wrong_refuse"],
            "错误作答",
            stats["wrong_cite"],
        )
        for q in REFUSALS:
            assert kb.answer(q) == "证据不足", q
        print("拒答题数", len(REFUSALS), "全部正确拒答")
        start = perf_counter()
        results = [kb.answer(q) for q in CASES]
        print("五问端到端 ms", round((perf_counter() - start) * 1000, 3))
        kb.close()
