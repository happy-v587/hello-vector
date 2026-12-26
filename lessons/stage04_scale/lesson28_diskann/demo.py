"""教学版 Beam Search：内存里的近似分数挑候选，读盘取邻接表与
精确坐标。候选表与精确结果集合分开维护，每轮发起的读取数受限
于束宽 W。缓存命中不产生读取。[教学实现，非原版 DiskANN]"""


def beam_search(graph, points, codes, cache, entry, q, width, limit=6):
    approx = lambda p: abs(codes[p] - q)
    exact = lambda p: abs(points[p] - q)
    candidates = [entry]
    reads, fetched, results = 0, set(), []
    rounds = []
    while candidates and len(fetched) < limit:
        fresh = [p for p in candidates if p not in fetched]
        batch = sorted(fresh, key=approx)[:width]
        if not batch:
            break
        events = []
        for p in batch:
            fetched.add(p)
            if p in cache:
                events.append((p, "缓存"))
            else:
                reads += 1
                events.append((p, "读盘"))
            results = sorted(set(results) | {p}, key=exact)[:limit]
        candidates = sorted(
            set(candidates) | {y for p, _ in events for y in graph.get(p, [])},
            key=approx,
        )[:limit * 2]
        rounds.append((batch, events, list(results), reads))
    return results, reads, rounds


if __name__ == "__main__":
    points = {i: i for i in range(8)}
    graph = {0: [1, 2], 1: [0, 3], 2: [0, 4], 3: [1, 5], 4: [2, 6], 5: [3, 7], 6: [4], 7: [5]}
    codes = {0: 0, 1: 2, 2: 1, 3: 4, 4: 3, 5: 6, 6: 5, 7: 8}  # 近似值，故意与坐标不同
    cache = {0, 1}
    q = 7.3
    for width in [1, 2]:
        results, reads, rounds = beam_search(graph, points, codes, cache, 0, q, width)
        shown = [(p, round(abs(points[p] - q), 1)) for p in results]
        print("束宽", width, "精确结果", shown, "读取次数", reads)
        for batch, events, best, used in rounds:
            print("  批次", batch, "事件", events, "当前精确结果", best, "累计读取", used)
