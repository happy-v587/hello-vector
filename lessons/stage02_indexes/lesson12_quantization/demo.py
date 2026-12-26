from math import dist

books = [[(0, 0), (1, 1)], [(8, 8), (9, 9)]]
for x in [(0.1, 0.2, 8.9, 9.1), (0.4, 0.2, 8.9, 9.1)]:
    codes = [
        min(range(len(b)), key=lambda j: dist(x[2 * i : 2 * i + 2], b[j]))
        for i, b in enumerate(books)
    ]
    decoded = sum((b[j] for b, j in zip(books, codes)), ())
    print("编码", codes, "解码", decoded, f"误差 {dist(x, decoded):.3f}")
