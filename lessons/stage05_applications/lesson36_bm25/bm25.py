"""BM25 教学实现：Lucene 风格 IDF，词数直接当词频（省略长度编码）。

空语料返回空分数；全部空文档（平均篇长为 0）时按长度相等处理，
不除零。权限过滤后零候选是合法状态，调用方应返回“证据不足”。"""

from math import log


def bm25(query, docs, k1=1.2, b=0.75):
    if not docs:
        return []  # 空语料：没有可打分对象，不能除零
    avg = sum(map(len, docs)) / len(docs)
    scores = [0.0] * len(docs)
    for word in sorted(set(query)):
        df = sum(word in doc for doc in docs)
        idf = log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, doc in enumerate(docs):
            freq = doc.count(word)
            if freq == 0:
                continue
            ratio = len(doc) / avg if avg else 1  # 平均篇长为 0：按等长处理
            length_norm = 1 - b + b * ratio
            scores[i] += idf * freq / (freq + k1 * length_norm)
    return scores


if __name__ == "__main__":
    docs = [s.split() for s in ["复制 错误 E42", "复制 错误 E55", "归档 备份"]]
    for word in ["复制", "E42"]:
        print(word, [round(x, 3) for x in bm25([word], docs)])
    print("空语料", bm25(["E42"], []))
    print("全空文档", bm25(["E42"], ["", ""]))
