from random import Random


class Graph:
    def __init__(self, m=4, build=10):
        self.m, self.build = m, build
        self.layers, self.entry, self.rng = [], None, Random(7)

    def beam(self, layer, q, start, width):
        seen, best = set(), [start]
        while any(x not in seen for x in best):
            x = next(x for x in best if x not in seen)
            seen.add(x)
            best = sorted(set(best) | set(layer[x]), key=lambda a: (abs(a - q), a))[
                :width
            ]
        return best

    def insert(self, x):
        h = 0
        while self.rng.random() < 0.4:
            h += 1
        seed = self.entry
        for i in reversed(range(len(self.layers))):
            layer = self.layers[i]
            candidates = self.beam(layer, x, seed, self.build if i <= h else 1)
            seed = candidates[0]
            if i <= h:
                layer[x] = candidates[: self.m]
                for y in layer[x]:
                    layer[y] = sorted(layer[y] + [x], key=lambda a: abs(a - y))[
                        : self.m
                    ]
        if h >= len(self.layers):
            self.entry = x
            while h >= len(self.layers):
                self.layers.append({x: []})

    def search(self, q, ef):
        seed = self.entry
        for layer in reversed(self.layers[1:]):
            seed = self.beam(layer, q, seed, 1)[0]
        return self.beam(self.layers[0], q, seed, ef)[0]


if __name__ == "__main__":
    g = Graph()
    for x in Random(2).sample(range(50), 50):
        g.insert(x)
    print("每层节点数", [len(layer) for layer in g.layers])
    for ef in [1, 8]:
        print("ef", ef, "找到", g.search(31.2, ef))
