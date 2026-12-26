rows = [("A", 1, 1), ("B", 2, 3), ("A", 3, 9), ("A", 4, None)]


def visible(rows):
    latest = {}
    for key, version, distance in sorted(rows, key=lambda r: r[1]):
        latest[key] = distance
    return {k: d for k, d in latest.items() if d is not None}


for cut in (2, 3, 4):
    print(cut, visible(rows[:cut]))
