"""PQ 距离查表：打印建表次数、查表次数，并对照原向量距离与
ADC 距离，让“压缩丢信息”变成可数的账。"""

from math import sqrt

books = [[(0, 0), (1, 1)], [(8, 8), (9, 9)]]
codes = {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (0, 0)}
doc_ids = ["doc0", "doc1", "doc2", "doc3"]


def adc(q):
    table = [
        [sum((a - b) ** 2 for a, b in zip(q[2 * i : 2 * i + 2], c)) for c in book]
        for i, book in enumerate(books)
    ]
    return table, [sum(t[j] for t, j in zip(table, code)) for code in codes.values()]


def original(q):
    decoded = {
        i: sum((b[j] for b, j in zip(books, code)), ())
        for i, code in codes.items()
    }
    return {
        i: sum((a - b) ** 2 for a, b in zip(q, v)) for i, v in decoded.items()
    }


for q in [(1, 0, 9, 8), (0, 0, 9, 9)]:
    table, scores = adc(q)
    print("表", table)
    for i, code in enumerate(codes.values()):
        print(doc_ids[i], code, "ADC", scores[i], "原向量距离", original(q)[i])
    # 成本账：建表 = 每个码本每项一次平方距离；查表 = 每文档每组一次加法
    builds = sum(len(book) for book in books)
    lookups = len(codes) * len(books)
    print("建表项数", builds, "查表次数", lookups)
