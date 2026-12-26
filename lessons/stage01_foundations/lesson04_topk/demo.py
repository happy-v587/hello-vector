from heapq import heappush, heappushpop


def topk(values, k):
    heap = []
    for i, d in enumerate(values):
        (heappush if len(heap) < k else heappushpop)(heap, (-d, -i))
    return sorted((-d, -i) for d, i in heap)


for distances in ([7, 2, 5, 1], [2, 2, 2]):
    result = topk(distances, 2)
    assert result == sorted((d, i) for i, d in enumerate(distances))[:2]
    print("距离和 ID", result)
