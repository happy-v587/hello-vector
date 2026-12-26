def walk(graph, q):
    route = [0]
    while True:
        x = route[-1]
        y = min([x] + graph[x], key=lambda v: abs(v - q))
        if x == y:
            return route
        route.append(y)


graph = {0: [4], 4: [0, 3], 3: [4, 10], 9: [10], 10: [3, 9]}
print(walk(graph, 10))
graph[0].append(9)
print(walk(graph, 10))
