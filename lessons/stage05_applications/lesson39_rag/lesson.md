# 第 39 课 · 如何让大模型根据知识库回答问题？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson38_rerank/lesson.md) · [下一课](../lesson40_evaluation/lesson.md)

## 文档到了，回答从哪句话来？

问“主库宕机后怎么恢复服务？”先保留原问句，再把“故障转移”作为查询扩展。按访问范围筛出可读材料，计算向量和关键词两份排名，融合后用主题规则重排，取预算内的证据。最后才把问题与原文交给生成器。这是本课组合方案，RAG 论文提供检索与生成结合的原理。[1](#r1)[2](#r2)[3](#r3)

### 让错误可以追溯

教学库给每段固定编号。先筛权限，再从可见集合召回。没有主题依据就返回“证据不足”。候选命中也只能说明有可供阅读的内容。下面只接受能在选中段落中逐字找到的完整句子，由程序附来源。它能防止这个小例子杜撰原文，不能证明选中的句子回答了问题。[4](#r4)

### 两种可复现的运行方式

默认用可读的主题向量和原文摘取，便于断点调试。另有[本地模型实验](../../../models.md)，把向量替换为 BGE 编码，把摘取交给 Qwen，并保留原始生成、校验和失败回退记录。数据是虚构的练习手册，不可直接用于生产故障处置。[5](#r5)[1](#r1)

### 阅读一次完整输出

```mermaid
flowchart TD
 P[公开语料 A、B、C] --> V[向量榜]
 P --> K[字符 BM25 榜]
 V --> F[按 ID 融合]
 K --> F
 F --> R{有匹配主题?}
 R -->|无| X[证据不足]
 R -->|有| E[选择原文]
 E --> G[可选模型摘录]
 G --> T{逐字一致?}
 T -->|是| Y[显示摘录和 ID]
 T -->|否| Z[回退原文和 ID]
```

真实模型运行时，“天气如何”也能排出 B、C、A。只要三篇候选都有分数，排名就会有第一名。规则层发现没有主题命中，才阻止它被拿去作答。若新问法没有写进规则，即使检索命中了也可能误拒答。[6](#r6)[7](#r7)

## 动手验证

在项目根目录运行[本课代码](rag.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [6](#r6)。

```sh
python3 lessons/stage05_applications/lesson39_rag/rag.py
```

```text
主库宕机后怎么恢复服务？
向量 ['B', 'A', 'C'] 字符 BM25 ['B', 'A', 'C'] 融合 ['B', 'A', 'C'] 主题筛选 ['B']
主库不可用时，请查阅故障转移手册。 [B]
如何恢复误删的表？
向量 ['A', 'B', 'C'] 字符 BM25 ['A', 'B', 'C'] 融合 ['A', 'B', 'C'] 主题筛选 ['A']
恢复误删的表时，请查阅表级恢复手册。 [A]
归档备份看哪里？
向量 ['C', 'A', 'B'] 字符 BM25 ['C', 'A', 'B'] 融合 ['C', 'A', 'B'] 主题筛选 ['C']
检查归档备份时，请查阅备份清单。 [C]
演练排班
向量 ['A', 'B', 'C'] 字符 BM25 ['A', 'B', 'C'] 融合 ['A', 'B', 'C'] 主题筛选 []
证据不足
天气如何？
向量 ['A', 'B', 'C'] 字符 BM25 ['A', 'B', 'C'] 融合 ['A', 'B', 'C'] 主题筛选 []
证据不足
```

尝试询问备份、一个只在受限资料出现的主题，以及无关问题。查看[语料](manual.json)，逐字核对回答与编号。下一课把“找错”和“说错”拆成不同测试。

进一步验证：用真实中文模型编码同一组问题，观察原始向量排名与最终返回是否一致。[7](#r7)

## 参考文献

<a id="r1"></a>[1] [Lewis 等，Retrieval-Augmented Generation，§2 Models](https://arxiv.org/pdf/2005.11401)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Microsoft，Hybrid search scoring，How RRF ranking works](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Sentence Transformers，Retrieve & Re-Rank，Retrieval 与 Re-Ranker](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] [Es 等，Ragas，Faithfulness](https://arxiv.org/pdf/2309.15217)（查阅于 2026-12-26）

<a id="r5"></a>[5] [Sentence Transformers，Semantic Search，Symmetric vs. Asymmetric Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] 本课实验 · [rag.py](rag.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r7"></a>[7] [BGE 与 Qwen 的模型版本、复现步骤和原始记录](../../../models.md)。
