"""教学版多层导航图：节点用外部 ID 管理，坐标只用于算距离。

与第 7 课的身份约定一致：相同 ID 拒绝插入；坐标相同的两个不同
ID 是两个节点。搜索返回 (距离, ID) 列表。本实现用几何抽层、
最近 M 邻居和有界候选池展示完整流程，省略论文的多样性启发式
与并发锁，不能用来预测 Faiss 性能。[教学简化]"""

from math import dist
from random import Random


class Graph:
    def __init__(self, m=4, build=10, seed=7):
        self.m, self.build, self.rng = m, build, Random(seed)
        self.layers = []  # 每层 dict: id -> 邻居 id 列表
        self.entry = None
        self.coords = {}  # id -> 坐标元组

    def beam(self, layer, q, start, width):
        """从 start 出发扩大候选池，保留离 q 最近的 width 个。"""
        if width < 1:
            raise ValueError("候选宽度必须为正")
        seen, best = set(), [start]
        while any(x not in seen for x in best):
            x = next(x for x in best if x not in seen)
            seen.add(x)
            merged = set(best) | set(layer[x])
            best = sorted(merged, key=lambda a: (dist(self.coords[a], q), a))[:width]
        return best

    def insert(self, id, vector):
        if id in self.coords:
            raise KeyError(f"ID {id} 已存在")
        vector = tuple(vector)
        h = 0
        while self.rng.random() < 0.4:
            h += 1
        self.coords[id] = vector
        if self.entry is None:
            self.entry = id
            while h >= len(self.layers):
                self.layers.append({id: []})
            return
        seed = self.entry
        for i in reversed(range(len(self.layers))):
            layer = self.layers[i]
            candidates = self.beam(layer, vector, seed, self.build if i <= h else 1)
            seed = candidates[0]
            if i <= h:
                # 先写新点到旧点的边，再尝试补反向边；旧点邻居满了要裁剪，
                # 所以不能假定每条边永久对称。
                layer[id] = candidates[: self.m]
                for y in layer[id]:
                    layer[y] = sorted(
                        layer[y] + [id],
                        key=lambda a: (dist(self.coords[a], self.coords[y]), a),
                    )[: self.m]
        if h >= len(self.layers):
            self.entry = id
            while h >= len(self.layers):
                self.layers.append({id: []})

    def search(self, q, ef):
        if ef < 1:
            raise ValueError("ef 必须为正")
        if self.entry is None:
            return []
        seed = self.entry
        for layer in reversed(self.layers[1:]):
            seed = self.beam(layer, q, seed, 1)[0]
        best = self.beam(self.layers[0], q, seed, ef)
        return [(dist(self.coords[i], q), i) for i in best]


if __name__ == "__main__":
    g = Graph()
    for i, x in enumerate(Random(2).sample(range(50), 50)):
        g.insert(1000 + i, (x,))
    print("每层节点数", [len(layer) for layer in g.layers])
    for ef in [1, 8]:
        print("ef", ef, "找到", g.search((31.2,), ef))
