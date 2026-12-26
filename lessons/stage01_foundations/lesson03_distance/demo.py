from math import dist, hypot, sumprod


def cosine(a, b):
    length = hypot(*a) * hypot(*b)
    if not length:
        raise ValueError("零向量没有方向")
    return sumprod(a, b) / length


q = (1, 0)
for x in [(4, 0), (1, 1), (9, 9)]:
    print(x, f"距离 {dist(q, x):.3f} 内积 {sumprod(q, x):g} 余弦 {cosine(q, x):.3f}")
