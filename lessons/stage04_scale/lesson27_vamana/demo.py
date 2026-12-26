def prune(p, candidates, alpha, limit):
    queue = set(candidates) - {p}
    edges = []
    while queue and len(edges) < limit:
        a = min(queue, key=lambda x: (abs(x - p), x))
        edges.append(a)
        queue = {b for b in queue if alpha * abs(a - b) > abs(p - b)}
    return edges


for alpha in [1, 2]:
    print("alpha", alpha, "出边", prune(0, [1, 3, -4], alpha, 2))
