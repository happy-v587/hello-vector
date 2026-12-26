# 第 40 课 · 如何判断整个系统做得好不好？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson39_rag/lesson.md)

## 1. 第一名错了，召回还能满分吗？

设只有 B 是相关证据，返回 [A,B]。前二命中一篇，因此 Precision@2=1/2，Recall@2=1/1。第 6 课比较的是精确向量邻居，这里比较人工标注的证据。两个分母来自不同答案集。[1](#r1)[2](#r2)[3](#r3)

## 2. 手算 NDCG 的 0.631

NDCG 把靠后收益打折，再除以理想顺序的收益。本课使用二值收益和 log₂(名次+1) 折扣。运行记录第一行的 0.631 全部可以手算，先算 DCG，再算 IDCG：

```text
排序 AB，B 是唯一相关证据，B 排第 2：
收益 = 1 / log2(2 + 1) = 1 / 1.585 ≈ 0.631 → DCG ≈ 0.631
理想顺序只有 1 个相关证据可排，它排第 1：
IDCG = 1 / log2(1 + 1) = 1 → NDCG = 0.631 / 1 = 0.631
```

改成 BA：B 排第 1，收益 = 1/log2(2) = 1，NDCG = 1/1 = 1。运行记录前两行的 DCG/IDCG 列就是这个分解。[4](#r4)[5](#r5)

## 3. 0.833→1.000 是谁的功劳？消融回答

上一版只比较“原词 0.833”与“组合方案 1.000”，多个变量同时改变，无法归因。本课把每个开关单独开一遍，**训练集调规则、开发集报消融、测试集只测一次**，三套问题集互相独立：

```text
配置 训练MRR@2 开发MRR@2 测试MRR@2
原词字符重合 1.0 1.0 1.0
+查询扩展 1.0 1.0 1.0
+双路融合 0.833 0.833 0.833
+主题筛选 1.0 1.0 0.667
```

结论与上一版完全不同：在这份语料上，**双路融合让 MRR 下降**（0.833），主题筛选把它拉回 1.0——但测试集上主题筛选又降到 0.667。开发集逐问表显示融合把“每日备份”的正确证据从第 1 挤到第 2；测试集下降的直接原因是**错误拒答 1 次**（“怎么把主库切到从库”没有命中任何主题规则）。能定位是哪一步改善/退化，才是消融的意义：组合方案的样例分数更高，不等于每个组件都有贡献。[6](#r6)

## 4. 忠实度要对着实际答案算

即使第一名正确，生成也可能多说一句。把回答拆成可核实的断言，能由证据支持的数量除以总断言数，得到一种忠实度口径。上一版用固定标签 `[True, False]` 求均值，与 `answer()` 产生的答案没有关系；本课改为：**对实际答案逐句拆断言，逐条核对断言是否出自引用原文**，并分类统计错误拒答、错误作答（引用错证据）和引用错误。运行记录里 `实际答案忠实度 10 / 10 错误拒答 1 错误作答 0`：10 条断言全部出自引用原文，但有一个本该回答的问题被规则拒答。拒答另记，避免空答案拿到虚假高分。[7](#r7)

## 5. 分层评测各自管什么

| 层 | 指标 | 回答的问题 |
|---|---|---|
| 索引 | 第 6 课 Recall@K | 是否找回精确近邻 |
| 检索 | MRR、NDCG、命中 | 正确证据排第几 |
| 生成 | 断言忠实度、错误拒答/作答 | 回答是否忠于证据 |

若检索没命中，先查切分和候选；若命中却回答无据，检查上下文和生成。真实部署应按模型分词器分别统计输入、输出 Token，乘对应单价；离线抽取没有调用付费接口。[8](#r8)[9](#r9)[7](#r7)

## 动手验证

在项目根目录运行[本课代码](evaluate.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [10](#r10)。

```sh
python3 lessons/stage05_applications/lesson40_evaluation/evaluate.py
```

```text
AB P/R/RR/NDCG 0.5 1.0 0.5 0.631 DCG 0.631 IDCG 1.000
BA P/R/RR/NDCG 0.5 1.0 1.0 1.000 DCG 1.000 IDCG 1.000
配置 训练MRR@2 开发MRR@2 测试MRR@2
原词字符重合 1.0 1.0 1.0
+查询扩展 1.0 1.0 1.0
+双路融合 0.833 0.833 0.833
+主题筛选 1.0 1.0 0.667
开发集逐问（正确证据的名次）
主库故障转移后怎么切？ 1 1 1 1
误删表后怎么找回？ 1 1 1 1
每日备份在哪看？ 1 1 2 1
实际答案忠实度 10 / 10 错误拒答 1 错误作答 0
拒答题数 2 全部正确拒答
五问端到端 ms 0.136
```

把证据从第二名移到第一名，比较前两行。再给语料加入一篇文字相似但结论不同的文档，检查哪个环节先退化。最终交付时把实测、模拟、未验证项目分栏记录。

## 参考文献

<a id="r1"></a>[1] [NIST trec_eval，m_P.c · te_calc_P · L51–82，Precision at cutoffs](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_P.c#L51-L82)（查阅于 2026-12-26）

<a id="r2"></a>[2] [NIST trec_eval，m_recall.c · te_calc_recall · L43–77，Recall at cutoffs](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_recall.c#L43-L77)（查阅于 2026-12-26）

<a id="r3"></a>[3] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r4"></a>[4] [NIST trec_eval，m_recip_rank.c · te_calc_recip_rank · L34–51，首个相关结果的倒数排名](https://github.com/usnistgov/trec_eval/blob/5a3423cf19024371c2ca8c666ac70d83b4a36b71/m_recip_rank.c#L34-L51)（查阅于 2026-12-26）

<a id="r5"></a>[5] [scikit-learn，ndcg_score，定义与示例](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] [本课实验](evaluate.py) · [消融与三套问题集实现](../../stage05_applications/lesson40_evaluation/evaluate.py)。

<a id="r7"></a>[7] [Es 等，Ragas，Faithfulness](https://arxiv.org/pdf/2309.15217)（查阅于 2026-12-26）

<a id="r8"></a>[8] [Hugging Face，LLM Course，第 2 章 Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4)（查阅于 2026-12-26）

<a id="r9"></a>[9] [Sentence Transformers，Retrieve & Re-Rank，Retrieval 与 Re-Ranker](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)（查阅于 2026-12-26）

<a id="r10"></a>[10] 本课实验 · [evaluate.py](evaluate.py) · [运行记录](output.txt) · 复现命令见上文。
