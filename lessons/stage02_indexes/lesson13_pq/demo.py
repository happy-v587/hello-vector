books = [[(0, 0), (1, 1)], [(8, 8), (9, 9)]]
for q in [(1, 0, 9, 8), (0, 0, 9, 9)]:
    table = [
        [sum((a - b) ** 2 for a, b in zip(q[2 * i : 2 * i + 2], c)) for c in book]
        for i, book in enumerate(books)
    ]
    print("表", table)
    for code in [(0, 1), (1, 1)]:
        print(code, sum(t[j] for t, j in zip(table, code)))
