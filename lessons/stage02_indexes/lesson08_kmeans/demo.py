def train(xs, centers):
    for step in range(20):
        groups = [[] for _ in centers]
        for i, x in enumerate(xs):
            j = min(range(len(centers)), key=lambda j: abs(x - centers[j]))
            groups[j].append(i)
        print("中心", centers, "成员 ID", groups)
        new = [
            sum(xs[i] for i in g) / len(g) if g else c for c, g in zip(centers, groups)
        ]
        if centers == new:
            return groups
        centers = new
    raise RuntimeError("尚未稳定")


train([0, 1, 2, 8, 9, 10], [0, 8])
