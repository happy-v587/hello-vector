from itertools import combinations

versions = {"A": 8, "B": 8, "C": 7}
groups = [set(g) for g in combinations(versions, 2)]
print("最小交集", min(len(a & b) for a in groups for b in groups))
print(
    "读 C",
    versions["C"],
    "A 下线后剩余",
    {k: v for k, v in versions.items() if k != "A"},
)
