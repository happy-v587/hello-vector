"""多维残差走一遍：选桶 → 残差 → 码本编码 → ADC 查表 → 精排。

两个二维文档都落在中心 (100, 50) 附近，残差只在第一维有差距；
码本把 1.4 和 1.1 都近似成 0.01 的 ADC 平局，按 ID 排错，
扩大候选后原向量精排修正。隔离“分桶误差”与“量化误差”。"""

from math import dist

centers = [(100, 0), (100, 50)]
docs = {"d1": (101.4, 48), "d2": (101.1, 48)}
q = (101.1, 48)
books = [[(1.0, -2), (1.2, -2)]]

center = min(centers, key=lambda c: dist(q, c))
print("查询", q, "最近中心", center, "残差", (round(q[0] - center[0], 1), q[1] - center[1]))
print("残差码本", books[0])

codes, adc = {}, {}
for key, v in docs.items():
    residual = (v[0] - center[0], v[1] - center[1])
    j = min(range(len(books[0])), key=lambda j: dist(residual, books[0][j]))
    codes[key] = j
    adc[key] = round(dist((q[0] - center[0], q[1] - center[1]), books[0][j]) ** 2, 2)
    print(key, "残差", (round(residual[0], 1), residual[1]), "编码", j,
          "ADC", adc[key], "原距离", round(dist(q, v), 1))

order = sorted(docs, key=lambda k: (adc[k], k))
print("ADC 同分按 ID：", order, "（d1 在前，量化把两者压成平局）")
for count in [1, 2]:
    reranked = min(order[:count], key=lambda k: dist(q, docs[k]))
    print("候选", order[:count], "精排第一", reranked)
