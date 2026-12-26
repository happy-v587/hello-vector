"""全局 Top-K 合并：局部前二论证、分数方向统一、部分失败契约。"""


def merge(parts, deadline):
    missing = [name for name, (ms, rows) in parts.items() if ms > deadline]
    hits = sorted(
        d for ms, rows in parts.values() if ms <= deadline for d in sorted(rows)[:2]
    )
    return hits[:2], missing


parts = {"A": (3, [1, 4, 8]), "B": (30, [2, 3, 9])}
for budget in [40, 10]:
    result, missing = merge(parts, budget)
    print("预算 ms", budget, "结果和未返回分片", (result, missing))
    print("完整" if not missing else "部分", "结果需要告诉调用方：缺了", missing)


def merge_mixed(parts):
    """A 片给距离（越小越好），B 片给相似度（越大越好），不能直接合并。"""
    a = parts["A"]  # [(距离, id)]
    b = parts["B"]  # [(相似度, id)]
    b_as_distance = [(-score, i) for score, i in b]
    merged = sorted(a + b_as_distance)[:2]
    return merged


print("方向统一后合并", merge_mixed({"A": [(1, "x"), (4, "y")], "B": [(0.9, "z")]}))
