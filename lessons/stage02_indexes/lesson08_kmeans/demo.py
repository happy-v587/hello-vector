"""K-means 教学实现：一维手算、初值变化、空组反例、逐维质心。"""


def train_1d(xs, centers, steps=20):
    for step in range(steps):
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


def train_2d(xs, centers, steps=20):
    """二维：质心是每个维度的平均值，成员按欧氏距离分配。"""
    for step in range(steps):
        groups = [[] for _ in centers]
        for i, x in enumerate(xs):
            j = min(
                range(len(centers)),
                key=lambda j: sum((a - b) ** 2 for a, b in zip(x, centers[j])),
            )
            groups[j].append(i)
        new = []
        for c, g in zip(centers, groups):
            if not g:
                new.append(c)  # 空组保留旧中心
                continue
            new.append([sum(xs[i][k] for i in g) / len(g) for k in range(2)])
        if centers == new:
            print("逐维质心", centers)
            return groups
        centers = new
    raise RuntimeError("尚未稳定")


if __name__ == "__main__":
    train_1d([0, 1, 2, 8, 9, 10], [0, 8])
    train_1d([0, 1, 2, 8, 9, 10], [0, 1])
    print("局部最优反例：点 0、3、4、5、9，初始中心 0 和 5")
    train_1d([0, 3, 4, 5, 9], [0, 5])
    print("空组反例：第二个中心远在 (100,100)，第一轮没人选它")
    train_2d([[0, 0], [0, 1], [1, 0], [8, 8], [9, 8], [8, 9]], [[0, 0], [100, 100]])
    print("逐维质心（正常初值）")
    train_2d([[0, 0], [0, 1], [1, 0], [8, 8], [9, 8], [8, 9]], [[0, 0], [8, 8]])
