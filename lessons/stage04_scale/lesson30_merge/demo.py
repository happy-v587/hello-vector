def merge(parts, deadline):
    missing = [name for name, (ms, rows) in parts.items() if ms > deadline]
    hits = sorted(
        d for ms, rows in parts.values() if ms <= deadline for d in sorted(rows)[:2]
    )
    return hits[:2], missing


parts = {"A": (3, [1, 4, 8]), "B": (30, [2, 3, 9])}
for budget in [40, 10]:
    print("预算 ms", budget, "结果和未返回分片", merge(parts, budget))
