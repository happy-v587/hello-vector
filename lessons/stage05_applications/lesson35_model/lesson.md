# 第 35 课 · 如何选择适合业务的 Embedding 模型？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson34_chunk/lesson.md) · [下一课](../lesson36_bm25/lesson.md)

## 一个看似相关的错误答案

“主库宕机如何恢复服务”和“主库如何恢复已删除的表”共享很多字，却要求不同文档。把后者刻意放在候选里，就得到一个困难负例。比较模型前先标注问题需要的证据，冻结文档、切分和训练外测试问题。[1](#r1)[2](#r2)

### 把选型拆成两道题

第一道是能否使用。检查中文和跨语言需求、最大输入长度、超长内容截断、向量维度及索引兼容性。第二道是能否选对。对同一批问题算前几名命中和排名，再对照编码耗时和向量大小。MTEB 的跨任务评测提供方法参考，不能替你回答数据库术语是否被理解。[1](#r1)[3](#r3)[4](#r4)

### 模型更新如何避免混用？

即使维度没变，两个模型的坐标也未必对齐。本课建议保留旧版本，重编码全部文档建一份新索引，分别用对应查询编码器回放同一问题集，确认后切换，保留回退入口。[2](#r2)[5](#r5)

下面把字面重合与人工同义映射作为两个可解释的基线。真实模型对照见[模型对比实验](../model_experiments.py)：固定语料、切分、问题与标签，两个真实编码器（BGE small-zh 与 Qwen2.5-0.5B）分别报告命中、编码延迟与维度。[2](#r2)

真实模型与规则基线分开报告，互不冒充：BGE 命中 3/3，Qwen-last 命中 1/3——把通用聊天模型拿来做嵌入，效果好与坏都取决于任务，这正是选型要测的原因。编码器变化与规则变化是两件事：规则命中不叫“模型学会”，模型落后也不说明规则更好，选型按业务目标（质量、延迟、资源）做决定。[7](#r7)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [6](#r6)。

```sh
python3 lessons/stage05_applications/lesson35_model/demo.py
```

```text
主库宕机恢复服务 → 主库恢复删除的表
删除的表 → 主库恢复删除的表
备份 → 归档备份
命中 2 / 3
主库宕机恢复服务 → 故障转移
删除的表 → 主库恢复删除的表
备份 → 归档备份
命中 3 / 3
```

给测试集再加一个“怎么恢复主库上误删的表”。如果只是看见“主库”就选故障转移，错误来自哪里？下一课专门保留错误码这种必须精确匹配的线索。

进一步验证：运行[模型对比实验](../model_experiments.py)，用两个真实编码器编码同一组问题，观察原始向量排名与最终返回是否一致；训练/开发/测试三套问题集独立，见第 40 课的消融。[7](#r7)

## 参考文献

<a id="r1"></a>[1] [Muennighoff 等，MTEB，Retrieval 与 Results](https://arxiv.org/pdf/2210.07316)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Sentence Transformers，Semantic Search，Symmetric vs. Asymmetric Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Hugging Face，LLM Course，第 2 章 Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4)（查阅于 2026-12-26）

<a id="r4"></a>[4] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r5"></a>[5] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r7"></a>[7] [BGE 与 Qwen 的模型版本、复现步骤和原始记录](../../../models.md)。
