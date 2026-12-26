"""贪心图搜索：打印每一步的候选与选择，并演示“只接受改善会停住”
与“允许一步暂时变差”两条路径。"""


def walk(graph, q, allow_worse=False):
    route, seen = [0], {0}
    while True:
        x = route[-1]
        neighbors = sorted(
            [x] + graph[x], key=lambda v: (abs(v - q), v)
        )
        if allow_worse:
            # 允许一步暂时变差：走未被访问过的邻居里最好的
            options = [v for v in neighbors if v not in seen]
        else:
            options = neighbors
        if not options:
            return route
        y = options[0]
        print("在", x, "候选", neighbors, "选择", y)
        if y == x:
            return route
        route.append(y)
        seen.add(y)


graph = {0: [4], 4: [0, 3], 3: [4, 10], 9: [10], 10: [3, 9]}
print("只接受改善")
print(walk(graph, 10))
graph[0].append(9)
print("加一条远路")
print(walk(graph, 10))
print("允许一次暂时变差（无远路的图）")
graph[0].remove(9)
print(walk(graph, 10, allow_worse=True))
