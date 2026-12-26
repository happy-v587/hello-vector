from math import log


def bm25(query, docs, k1=1.2, b=0.75):
    avg = sum(map(len, docs)) / len(docs)
    scores = [0.0] * len(docs)
    for word in sorted(set(query)):
        df = sum(word in doc for doc in docs)
        idf = log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, doc in enumerate(docs):
            freq = doc.count(word)
            scores[i] += idf * freq / (freq + k1 * (1 - b + b * len(doc) / avg))
    return scores


if __name__ == "__main__":
    docs = [s.split() for s in ["复制 错误 E42", "复制 错误 E55", "归档 备份"]]
    for word in ["复制", "E42"]:
        print(word, [round(x, 3) for x in bm25([word], docs)])
