def fuse(*lists, c=60):
    scores = {}
    for ranking in lists:
        for rank, key in enumerate(dict.fromkeys(ranking), 1):
            scores[key] = scores.get(key, 0) + 1 / (c + rank)
    return sorted(scores, key=lambda k: (-scores[k], k))


if __name__ == "__main__":
    print(fuse(["A", "B"], ["C", "B"]))
