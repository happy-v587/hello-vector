# 第 40 课 · 如何判断整个系统做得好不好？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson39_rag/lesson.md)

## 第一名错了，召回还能满分吗？

设只有 B 是相关证据，返回 [A,B]。前二命中一篇，因此 Precision@2=1/2，Recall@2=1/1。第 6 课比较的是精确向量邻居，这里比较人工标注的证据。两个分母来自不同答案集。[1](#r1)[2](#r2)[3](#r3)

### 给排名和回答分别打分

第一篇相关证据排第二，倒数排名是 1/2，跨问题取平均称 MRR。NDCG 把靠后收益打折，再除以理想顺序的收益。这里使用二值收益和 log₂(名次+1) 折扣，本例单独处理没有相关证据的拒答题，不把它们混入排名均值。[4](#r4)[5](#r5)

即使第一名正确，生成也可能多说一句。把回答拆成可核实的断言，能由证据支持的数量除以总断言数，得到一种忠实度口径。实验用人工给定的真假标签，不能替代独立标注。拒答要另记，避免空答案拿到虚假高分。[6](#r6)

### 做一次小型对照

固定题目和标注，第一轮只看原词重合，第二轮启用第 39 课的混合检索。报告逐题名次和端到端耗时。若检索没命中，先查切分和候选；若命中却回答无据，检查上下文和生成。真实部署应按模型分词器分别统计输入、输出 Token，乘对应单价。离线抽取没有调用付费接口。[7](#r7)[8](#r8)[6](#r6)

## 动手验证

在项目根目录运行[本课代码](evaluate.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [9](#r9)。

```sh
python3 lessons/stage05_applications/lesson40_evaluation/evaluate.py
```

```text
AB P/R/RR/NDCG 0.5 1.0 0.5 0.631
BA P/R/RR/NDCG 0.5 1.0 1.0 1.0
教学断言忠实度 0.5
原词 主库宕机后怎么恢复服务？ ['A', 'B', 'C']
原词 如何恢复误删的表？ ['A', 'B', 'C']
原词 归档备份看哪里？ ['C', 'A', 'B']
MRR@2 0.833
混合与主题筛选 主库宕机后怎么恢复服务？ ['B']
混合与主题筛选 如何恢复误删的表？ ['A']
混合与主题筛选 归档备份看哪里？ ['C']
MRR@2 1.0
五问端到端 ms 0.095
后两问拒答数 2
```

把证据从第二名移到第一名，比较前两行。再给语料加入一篇文字相似但结论不同的文档，检查哪个环节先退化。最终交付时把实测、模拟、未验证项目分栏记录。

## 参考文献

<a id="r1"></a>[1] [NIST trec_eval，m_P.c · te_calc_P · L51–82，Precision at cutoffs](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_P.c#L51-L82)（查阅于 2026-12-26）

<a id="r2"></a>[2] [NIST trec_eval，m_recall.c · te_calc_recall · L43–77，Recall at cutoffs](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_recall.c#L43-L77)（查阅于 2026-12-26）

<a id="r3"></a>[3] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r4"></a>[4] [NIST trec_eval，m_recip_rank.c · te_calc_recip_rank · L34–51，首个相关结果的倒数排名](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_recip_rank.c#L34-L51)（查阅于 2026-12-26）

<a id="r5"></a>[5] [scikit-learn，ndcg_score，定义与示例](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] [Es 等，Ragas，Faithfulness](https://arxiv.org/pdf/2309.15217)（查阅于 2026-12-26）

<a id="r7"></a>[7] [Hugging Face，LLM Course，第 2 章 Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4)（查阅于 2026-12-26）

<a id="r8"></a>[8] [Sentence Transformers，Retrieve & Re-Rank，Retrieval 与 Re-Ranker](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)（查阅于 2026-12-26）

<a id="r9"></a>[9] 本课实验 · [evaluate.py](evaluate.py) · [运行记录](output.txt) · 复现命令见上文。
