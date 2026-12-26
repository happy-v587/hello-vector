# 第 38 课 · 如何把最有价值的文档排在前面？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson37_hybrid/lesson.md) · [下一课](../lesson39_rag/lesson.md)

## 两篇都说“恢复”，究竟恢复什么？

查询“恢复服务”，候选一讲“恢复表”，候选二讲“主库故障后恢复服务”。如果第一轮只保留一篇错误候选，下一轮再精细也没有机会。先扩大候选数，再比较重排的收益。[1](#r1)

### 两种阅读方式

Bi-Encoder 分开读问题和文档，文档向量可以提前算好。Cross-Encoder 把问题和每个候选一起输入，模型能在两段文字之间建立联系，但每个新问题都要重新评估候选对。于是第一轮负责找一批，第二轮负责把证据推到前面。[2](#r2)[1](#r1)

### 给重排分配时间

假设总预算 100 ms，其他环节已经用了 60 ms。若串行评估一对耗时 4 ms，理想上限为 10 对，实际要给调度留余量。批量推理时应直接量整批耗时。**候选数、质量与成本是三角关系**：候选太少，好文档没进候选集（本课第一段的反例）；候选太多，重排时间和成本线性上升；质量只在“候选集里真有更好的文档”时才能被重排提上来。下例用短语匹配代理联合评分，只说明候选数的影响，未调用神经重排模型。[1](#r1)

真实重排模型的对照见[模型对比实验](../model_experiments.py)：同一候选集上，规则基线、Qwen 逐对“相关/不相关”判断（真实模型）、以及 `--rerank` 指向专用重排模型时的 llama-retrieval 通道分别报告。规则变化与模型变化分开报告，专用重排模型的下载与诊断见 [models.md](../../../models.md)。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage05_applications/lesson38_rerank/demo.py
```

```text
候选 1 第一名 恢复删除的表
候选 2 第一名 主库故障后恢复服务
候选 3 第一名 主库故障后恢复服务
```

把“恢复服务”换成同义表达，观察规则失效。下一课让回答者只能从选中的原文里提取证据。

## 参考文献

<a id="r1"></a>[1] [Sentence Transformers，Retrieve & Re-Rank，Retrieval 与 Re-Ranker](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Reimers 与 Gurevych，Sentence-BERT，§3 Model](https://arxiv.org/pdf/1908.10084)（查阅于 2026-12-26）

<a id="r3"></a>[3] [BGE 与 Qwen 的模型版本、复现步骤和原始记录](../../../models.md)。

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
