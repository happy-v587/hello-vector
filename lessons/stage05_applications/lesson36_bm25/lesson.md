# 第 36 课 · 为什么搜错误码时，向量检索可能不如关键词检索？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson35_model/lesson.md) · [下一课](../lesson37_hybrid/lesson.md)

## 一串错误码为什么值得单独保留？

假设两篇手册都有“复制 错误”，只有一篇写了教学错误码 E42。先把文字切成词，为每个词记录出现过的文档 ID，这就是关键词倒排表。它和第 8 课都能从一个键找回文档，区别是这里的键来自原文里的词。[1](#r1)[2](#r2)

### 从计数到打分

把每个词当一个位置，一篇文章通常只填词表中少数位置，叫稀疏表示。对比第 2 课的稠密句向量。TF 是文档里的词频，IDF 给少数文档出现的词更高权重。TF-IDF 将两者相乘。[1](#r1)[3](#r3)

### 手算 BM25 的一项

本例使用 Lucene 风格 IDF：ln(1+(N−df+0.5)/(df+0.5))。N 为总篇数，df 是包含该词的篇数。词频 f 的贡献乘以 f/(f+k₁×(1−b+b×篇长/平均篇长))。相同篇长下反复堆词收益递减，b 控制长度修正。这里直接用词数，省略 Lucene 长度编码。[4](#r4)[5](#r5)[6](#r6)

## 动手验证

在项目根目录运行[本课代码](bm25.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [7](#r7)。

```sh
python3 lessons/stage05_applications/lesson36_bm25/bm25.py
```

```text
复制 [0.203, 0.203, 0.0]
E42 [0.424, 0.0, 0.0]
```

增加另一篇含 E42 的文档，看 IDF 怎么变。若用户根本没写错误码，就要把语义检索也接回来。

## 参考文献

<a id="r1"></a>[1] [scikit-learn，Feature extraction，Text feature extraction 与 Tf–idf term weighting](https://scikit-learn.org/stable/modules/feature_extraction.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [Reimers 与 Gurevych，Sentence-BERT，§3 Model](https://arxiv.org/pdf/1908.10084)（查阅于 2026-12-26）

<a id="r4"></a>[4] [lucene · BM25Similarity.java · idf · L100–105](https://github.com/apache/lucene/blob/e913796758de3d9b9440669384b29bec07e6a5cd/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java#L100-L105)，提交 `e913796758de3d9b9440669384b29bec07e6a5cd`

<a id="r5"></a>[5] [lucene · BM25Similarity.java · scorer · L176–185](https://github.com/apache/lucene/blob/e913796758de3d9b9440669384b29bec07e6a5cd/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java#L176-L185)，提交 `e913796758de3d9b9440669384b29bec07e6a5cd`

<a id="r6"></a>[6] [lucene · BM25Similarity.java · BM25Scorer.score · L210–234](https://github.com/apache/lucene/blob/e913796758de3d9b9440669384b29bec07e6a5cd/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java#L210-L234)，提交 `e913796758de3d9b9440669384b29bec07e6a5cd`

<a id="r7"></a>[7] 本课实验 · [bm25.py](bm25.py) · [运行记录](output.txt) · 复现命令见上文。
