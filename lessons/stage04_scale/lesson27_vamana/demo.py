"""Vamana 图构建（DiskANN 原论文算法 1–3 的教学版）：

GreedySearch 记录访问集 → 合并旧出边 → RobustPrune 裁剪 →
反向边超限裁剪 → 第二遍加宽候选。两遍都要维护反向边，否则
重剪会让图断开；覆盖率从入口实测，局部边长不能证明全图可达。
[教学实现，非原版 C++]"""


def greedy_search(graph, points, start, q, limit):
    """算法 1 的教学版：从 start 出发，保留离 q 最近的 limit 个候选，
    逐轮扩展其中未访问点的邻居。返回 (候选, 访问集)。"""
    visited, candidates = set(), [start]
    while any(p not in visited for p in candidates):
        p = next(p for p in candidates if p not in visited)
        visited.add(p)
        candidates = sorted(
            set(candidates) | set(graph.get(p, [])),
            key=lambda x: (abs(points[x] - q), x),
        )[:limit]
    return candidates, visited


def robust_prune(p, candidates, alpha, limit, points):
    """算法 2 的教学版：先选最近点，凡能被更近点遮挡的移除。"""
    queue = set(candidates) - {p}
    edges = []
    while queue and len(edges) < limit:
        a = min(queue, key=lambda x: (abs(points[x] - points[p]), x))
        edges.append(a)
        queue = {
            b for b in queue if alpha * abs(points[a] - points[b]) > abs(points[p] - points[b])
        }
    return edges


def build(points, alpha, degree, candidate_limit, entry=0, passes=2, back_edges=True):
    """按原论文两遍流程建图。back_edges=False 时第二遍重剪不补
    反向边，用来观察图是怎样断开的。"""
    graph = {entry: []}

    def link(p, edges):
        graph[p] = edges
        if not back_edges:
            return
        for y in edges:
            graph[y] = sorted(
                set(graph[y]) | {p},
                key=lambda x: (abs(points[x] - points[y]), x),
            )[:degree]  # 反向边超限裁剪

    for p in list(points)[1:]:
        graph[p] = []
        candidates, _ = greedy_search(graph, points, entry, points[p], candidate_limit)
        link(p, robust_prune(p, candidates, alpha, degree, points))
    for _ in range(passes - 1):
        for p in points:
            candidates, _ = greedy_search(graph, points, entry, points[p], candidate_limit * 2)
            link(p, robust_prune(p, candidates, alpha, degree, points))
    return graph, entry


def coverage(graph, entry):
    """从入口做一次实测：访问集大小除以总点数。"""
    visited, frontier = {entry}, [entry]
    while frontier:
        p = frontier.pop()
        for y in graph.get(p, []):
            if y not in visited:
                visited.add(y)
                frontier.append(y)
    return len(visited), len(graph)


if __name__ == "__main__":
    points = {0: 0, 1: 1, 2: 3, 3: 8, 4: 9, 5: 10}
    graph, entry = build(points, alpha=1.2, degree=2, candidate_limit=3)
    print("两遍构图邻接表", dict(sorted(graph.items())))
    broken, _ = build(points, alpha=1.2, degree=2, candidate_limit=3, back_edges=False)
    for label, g in [("两遍都补反向边", graph), ("第二遍不补反向边", broken)]:
        reach, total = coverage(g, entry)
        print(label, "从入口可达", reach, "/", total, "覆盖率 %.2f" % (reach / total))
    # 追踪节点 3 的一轮：候选从哪来、剪掉了谁
    candidates, visited = greedy_search(graph, points, entry, points[3], 3)
    print("节点 3 的 GreedySearch 候选", candidates, "访问集", sorted(visited))
    kept = robust_prune(3, candidates, 1.2, 2, points)
    print("RobustPrune 后保留出边", kept, "（裁剪掉", sorted(set(candidates) - {3} - set(kept)), "）")
